use pyo3::{ffi, prelude::*, types::PyString};

const CAPACITY: usize = 24;

pub struct Plain {
    prefix: [u8; CAPACITY],
    suffix: [u8; CAPACITY],
    before: usize,
    after: usize,
}

impl Plain {
    pub fn new(prefix: &Bound<'_, PyString>, end: &Bound<'_, PyString>) -> Option<Self> {
        let prefix = prefix.to_str().ok()?.as_bytes();
        let end = end.to_str().ok()?.as_bytes();
        let mut codes = Self {
            prefix: [0; CAPACITY],
            suffix: [0; CAPACITY],
            before: prefix.len(),
            after: end.len(),
        };
        if !prefix.is_ascii() || !end.is_ascii() {
            return None;
        }
        codes
            .prefix
            .get_mut(..prefix.len())?
            .copy_from_slice(prefix);
        codes.suffix.get_mut(..end.len())?.copy_from_slice(end);
        Some(codes)
    }

    #[inline]
    pub fn render<'py>(&self, text: &Bound<'py, PyString>) -> PyResult<Option<Bound<'py, PyAny>>> {
        let ptr = text.as_ptr();
        // SAFETY: the caller passes a live exact str. Only access the data
        // after checking the representation and readiness on older runtimes.
        unsafe {
            #[cfg(not(Py_3_12))]
            if ffi::PyUnicode_IS_READY(ptr) == 0 {
                return Ok(None);
            }
            let n = ffi::PyUnicode_GET_LENGTH(ptr) as usize;
            if n == 0 || n > isize::MAX as usize - 2 * CAPACITY {
                return Ok(None);
            }
            match ffi::PyUnicode_KIND(ptr) {
                1 => {
                    #[cfg(not(Py_3_14))]
                    let ascii = ffi::PyUnicode_IS_ASCII(ptr) != 0;
                    #[cfg(Py_3_14)]
                    let ascii =
                        std::slice::from_raw_parts(ffi::PyUnicode_1BYTE_DATA(ptr), n).is_ascii();
                    if ascii && self.after == 5 && n >= 16 {
                        let bytes = std::slice::from_raw_parts(ffi::PyUnicode_1BYTE_DATA(ptr), n);
                        if *bytes[..16].iter().min().unwrap() <= 27 && self.single_sgr() {
                            return self.nested(text.py(), bytes);
                        }
                    }
                    self.copy::<u8, 16>(text, n, if ascii { 127 } else { 255 })
                }
                2 => self.copy::<u16, 8>(text, n, 0xffff),
                4 => self.copy::<u32, 4>(text, n, 0x10ffff),
                _ => Ok(None),
            }
        }
    }

    // SAFETY: T must be the canonical code unit type of text and max must
    // request that same representation. ASCII codes never widen the result.
    #[inline]
    unsafe fn copy<'py, T: Copy + Ord + From<u8>, const LANES: usize>(
        &self,
        text: &Bound<'py, PyString>,
        n: usize,
        max: u32,
    ) -> PyResult<Option<Bound<'py, PyAny>>> {
        let len = self.before + n + self.after;
        unsafe {
            let out =
                Bound::from_owned_ptr_or_err(text.py(), ffi::PyUnicode_New(len as isize, max))?;
            let src = std::slice::from_raw_parts(ffi::PyUnicode_DATA(text.as_ptr()).cast::<T>(), n);
            let dst = ffi::PyUnicode_DATA(out.as_ptr()).cast::<T>();
            let body = dst.add(self.before);
            // Copy and check each block in one pass. A low control byte
            // sends us to the general renderer, including ESC and LF.
            let low = if n >= 1024 {
                copy_long::<T, LANES>(src, body)
            } else {
                let mut minima = [T::from(255); LANES];
                let (blocks, tail) = src.as_chunks::<LANES>();
                let (groups, remaining) = blocks.as_chunks::<4>();
                for (i, group) in groups.iter().enumerate() {
                    body.add(i * 4 * LANES)
                        .cast::<[[T; LANES]; 4]>()
                        .write(*group);
                    for k in 0..LANES {
                        let a = group[0][k].min(group[1][k]);
                        let b = group[2][k].min(group[3][k]);
                        minima[k] = minima[k].min(a.min(b));
                    }
                }
                for (j, block) in remaining.iter().enumerate() {
                    let i = groups.len() * 4 + j;
                    body.add(i * LANES).cast::<[T; LANES]>().write(*block);
                    for k in 0..LANES {
                        minima[k] = minima[k].min(block[k]);
                    }
                }
                let mut low = minima.into_iter().min().unwrap();
                for (i, &c) in tail.iter().enumerate() {
                    body.add(n - tail.len() + i).write(c);
                    low = low.min(c);
                }
                low
            };
            for (i, &c) in self.prefix[..self.before].iter().enumerate() {
                dst.add(i).write(c.into());
            }
            for (i, &c) in self.suffix[..self.after].iter().enumerate() {
                body.add(n + i).write(c.into());
            }
            if low <= T::from(27) {
                if max == 127 && self.single_sgr() {
                    let bytes = std::slice::from_raw_parts(src.as_ptr().cast::<u8>(), n);
                    return self.nested(text.py(), bytes);
                }
                return Ok(None);
            }
            Ok(Some(out))
        }
    }
    // A single SGR close has the form ESC [ dd m. Multiple closes,
    // a leading reset and hyperlinks use the general rules instead.
    fn single_sgr(&self) -> bool {
        matches!(
            &self.suffix[..self.after],
            [27, b'[', b'0'..=b'9', b'0'..=b'9', b'm']
        ) && !self.prefix.starts_with(b"\x1b[0m")
    }

    // Both reset and the matching close reopen the same style. Record only
    // split points, then fill a single allocation. Many splits or a newline
    // defer to the full renderer without truncating the message.
    fn nested<'py>(&self, py: Python<'py>, s: &[u8]) -> PyResult<Option<Bound<'py, PyAny>>> {
        let mut offsets = [0; 16];
        let mut count = 0;
        let mut i = 0;
        let close = &self.suffix[..5];
        while i < s.len() {
            // In an ASCII word, the high bits after subtraction mark low
            // controls. A borrow may flag an extra byte, checked below.
            let mut mask = if let Some(word) = s[i..].first_chunk::<8>() {
                u64::from_le_bytes(*word).wrapping_sub(0x1c1c1c1c1c1c1c1c) & 0x8080808080808080
            } else {
                0x8080808080808080u64 >> ((8 - (s.len() - i)) * 8)
            };
            while mask != 0 {
                let pos = i + mask.trailing_zeros() as usize / 8;
                mask &= mask - 1;
                if s[pos] == 10 {
                    return Ok(None);
                }
                if s[pos] != 27 {
                    continue;
                }
                let tail = &s[pos..];
                let end = if tail.starts_with(close) {
                    pos + 5
                } else if tail.starts_with(b"\x1b[0m") {
                    pos + 4
                } else {
                    continue;
                };
                if count == offsets.len() {
                    return Ok(None);
                }
                offsets[count] = end;
                count += 1;
            }
            i += 8;
        }
        let Some(len) = s
            .len()
            .checked_add((count + 1) * self.before + 5)
            .and_then(|n| isize::try_from(n).ok())
        else {
            return Ok(None);
        };
        // All fragments are ASCII, and each recorded split adds one prefix.
        unsafe {
            let out = Bound::from_owned_ptr_or_err(py, ffi::PyUnicode_New(len, 127))?;
            let mut dst = ffi::PyUnicode_1BYTE_DATA(out.as_ptr());
            let mut prev = 0;
            for end in offsets[..count].iter().copied().chain([s.len()]) {
                if self.before == 5 {
                    std::ptr::copy_nonoverlapping(self.prefix.as_ptr(), dst, 5);
                } else {
                    std::ptr::copy_nonoverlapping(self.prefix.as_ptr(), dst, self.before);
                }
                dst = dst.add(self.before);
                std::ptr::copy_nonoverlapping(s.as_ptr().add(prev), dst, end - prev);
                dst = dst.add(end - prev);
                prev = end;
            }
            std::ptr::copy_nonoverlapping(close.as_ptr(), dst, 5);
            Ok(Some(out))
        }
    }
}

// SAFETY: dst points to src.len() fresh code units, N units occupy 16 bytes,
// and src.len() >= 4*N. Align the main stores and overlap the two edges so
// neither needs a scalar loop. Overlap does not change the minimum.
#[inline(never)]
unsafe fn copy_long<T: Copy + Ord, const N: usize>(src: &[T], dst: *mut T) -> T {
    debug_assert_eq!(N * size_of::<T>(), 16);
    debug_assert!(src.len() >= 4 * N);
    let n = src.len();
    let mut minima = *src.first_chunk::<N>().unwrap();
    unsafe {
        dst.cast::<[T; N]>().write(minima);
        let mut i = dst.align_offset(16);
        debug_assert!(i < N);
        while i <= n - 4 * N {
            let group = src.as_ptr().add(i).cast::<[[T; N]; 4]>().read();
            dst.add(i).cast::<[[T; N]; 4]>().write(group);
            for k in 0..N {
                minima[k] = minima[k].min(
                    group[0][k]
                        .min(group[1][k])
                        .min(group[2][k].min(group[3][k])),
                );
            }
            i += 4 * N;
        }
        let group = src.as_ptr().add(n - 4 * N).cast::<[[T; N]; 4]>().read();
        dst.add(n - 4 * N).cast::<[[T; N]; 4]>().write(group);
        for k in 0..N {
            minima[k] = minima[k].min(
                group[0][k]
                    .min(group[1][k])
                    .min(group[2][k].min(group[3][k])),
            );
        }
    }
    minima.into_iter().min().unwrap()
}
