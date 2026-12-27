# The wake word detector

| File | What it is | Terms |
|---|---|---|
| `melspectrogram.onnx`, `embedding.onnx` | Google's [speech embedding](https://arxiv.org/abs/2002.01322), as converted by [openWakeWord](https://github.com/dscripka/openWakeWord) | Apache-2.0 |
| `tillu.npz` | A small network trained for this project to notice "Tillu" | Non-commercial use only |

`tillu.npz` learned from about 950 synthetic [Piper](https://github.com/rhasspy/piper) voices. Most come from recordings
under CC BY 4.0 (LibriTTS-R, VCTK, IndicVoices-R). A few come from recordings that may not be used commercially (L2-ARCTIC
and the Hindi voices) or that have terms of their own (IndicTTS), so the file as a whole is not for commercial use. The
other speech it learned from is [LibriSpeech](https://www.openslr.org/12) and
[FLEURS](https://huggingface.co/datasets/google/fleurs), both CC BY 4.0.
