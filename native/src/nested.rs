use pyo3::{prelude::*, types::PyString};

// SGR start sequences do not introduce new closing codes. OSC links, on
// the other hand, may contain arbitrary text and need ordered replacement.
pub struct Rules {
    replacements: Vec<(String, String)>,
}

impl Rules {
    pub fn compile(style: &Bound<'_, super::StyleBase>) -> PyResult<Option<Self>> {
        let codes = style.getattr("_codes")?;
        let mut replacements: Vec<(String, String)> = Vec::new();
        for pair in codes.getattr("pairs")?.try_iter()? {
            let pair = pair?;
            let close: String = pair.getattr("end")?.extract()?;
            if !close.starts_with("\x1b[") {
                return Ok(None);
            }
            let start: String = pair.getattr("start")?.extract()?;
            // A second replacement for the same close inserts its start
            // immediately after the close, before earlier insertions.
            if let Some((_, prev)) = replacements.iter_mut().find(|(key, _)| *key == close) {
                prev.insert_str(0, &start);
            } else {
                replacements.push((close, start));
            }
        }
        Ok(Some(Self { replacements }))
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
        let mut out = String::with_capacity(prefix.len() + s.len() + end.len() + start.len());
        out.push_str(prefix);
        let mut from = 0;
        for (i, c) in s.match_indices(['\x1b', '\n']) {
            if c == "\n" {
                let body = s[from..i].strip_suffix('\r').unwrap_or(&s[from..i]);
                out.push_str(body);
                out.push_str(end);
                out.push_str(&s[from + body.len()..=i]);
                out.push_str(start);
                from = i + 1;
            } else {
                let rest = &s[i..];
                let (n, reopen) = if rest.starts_with("\x1b[0m") {
                    (4, start)
                } else if let Some((close, value)) = self
                    .replacements
                    .iter()
                    .find(|(key, _)| rest.starts_with(key))
                {
                    (close.len(), value.as_str())
                } else {
                    continue;
                };
                out.push_str(&s[from..i + n]);
                out.push_str(reopen);
                from = i + n;
            }
        }
        out.push_str(&s[from..]);
        out.push_str(end);
        Some(PyString::new(py, &out))
    }
}
