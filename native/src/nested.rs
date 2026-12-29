use pyo3::{prelude::*, types::PyString};

// SGR start sequences do not introduce new closing codes. OSC links, on
// the other hand, may contain arbitrary text and need ordered replacement.
pub struct Rules {
    lookup: [u8; 100],
    reopen: Vec<String>,
}

impl Rules {
    pub fn compile(codes: &super::Codes, py: Python<'_>) -> PyResult<Option<Self>> {
        if codes.link_offset.is_some() {
            return Ok(None);
        }
        let mut lookup = [0; 100];
        let mut reopen = vec![String::new()];
        for (start, close) in codes.pairs(py, codes.start.bind(py).to_str()?)? {
            let [27, b'[', tens @ b'0'..=b'9', ones @ b'0'..=b'9', b'm'] = close.as_bytes() else {
                return Ok(None);
            };

            // A second replacement for the same close inserts its start
            // immediately after the close, before earlier insertions.
            let index = &mut lookup[((tens - b'0') * 10 + ones - b'0') as usize];
            if *index == 0 {
                *index = reopen.len() as u8;
                reopen.push(start.to_owned());
            } else {
                reopen[*index as usize].insert_str(0, start);
            }
        }
        Ok(Some(Self { lookup, reopen }))
    }

    pub fn render<'py>(
        &self,
        codes: &super::Codes,
        text: &Bound<'py, PyString>,
    ) -> Option<Bound<'py, PyString>> {
        let py = text.py();
        let s = text.to_str().ok()?;
        let prefix = codes.prefix.bind(py).to_str().ok()?;
        let start = codes.start.bind(py).to_str().ok()?;
        let end = codes.end.bind(py).to_str().ok()?;
        let mut out = String::with_capacity(
            prefix.len() + s.len() + end.len() + start.len() + s.len().min(4096),
        );
        out.push_str(prefix);
        let mut from = 0;
        // A byte scan is safe here because both sentinels are ASCII.
        let bytes = s.as_bytes();
        let mut i = 0;
        while i < bytes.len() {
            if let Some(word) = bytes[i..].first_chunk::<8>() {
                // Only low ASCII can be LF or ESC. Borrow may flag an extra byte.
                let word = u64::from_le_bytes(*word);
                let mask = (!word & word.wrapping_sub(0x1c1c1c1c1c1c1c1c)) & 0x8080808080808080;
                if mask == 0 {
                    i += 8;
                    continue;
                }
                i += mask.trailing_zeros() as usize / 8;
            }
            if bytes[i] == b'\n' {
                let split = if i > from && bytes[i - 1] == b'\r' {
                    i - 1
                } else {
                    i
                };
                out.push_str(&s[from..split]);
                out.push_str(end);
                out.push_str(&s[split..=i]);
                out.push_str(start);
                from = i + 1;
            } else if bytes[i] == 27 {
                let (n, reopen) = match &bytes[i..] {
                    [_, b'[', b'0', b'm', ..] => (4, start),
                    [_, b'[', a @ b'0'..=b'9', b @ b'0'..=b'9', b'm', ..] => {
                        let j = self.lookup[((a - b'0') * 10 + b - b'0') as usize];
                        if j == 0 {
                            i += 5;
                            continue;
                        }
                        (5, self.reopen[j as usize].as_str())
                    }
                    _ => {
                        i += 1;
                        continue;
                    }
                };
                out.push_str(&s[from..i + n]);
                out.push_str(reopen);
                from = i + n;
                i = from;
                continue;
            }
            i += 1;
        }
        out.push_str(&s[from..]);
        out.push_str(end);
        Some(PyString::new(py, &out))
    }
}
