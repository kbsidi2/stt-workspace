# STT Workspace

Whisper 기반 음성 인식 및 텍스트 병합 자동화 스크립트

---

## 소개

이 저장소는 폴더 내 오디오 파일을 [faster-whisper](https://github.com/SYSTRAN/faster-whisper)로 일괄 변환하여 텍스트로 저장하고,  
변환된 텍스트 파일들을 타임스탬프 기준으로 하나의 파일로 병합하는 Python 스크립트를 제공합니다.

---

## 주요 스크립트

### 1. `faster_whisper_batch.py`

- 지정 폴더 내 오디오 파일(mp3, wav, m4a 등)을 Whisper로 변환하여 텍스트 파일로 저장
- ffmpeg를 이용한 오디오 노멀라이즈(음량 정규화) 자동 처리
- GPU/CPU 선택 가능, 변환 결과 로그 및 실패 로그 기록

### 2. `merge_txt_by_timestamp.py`

- 텍스트 파일명에 포함된 타임스탬프(YYYYMMDDhhmmss)를 추출해 시간순으로 정렬
- 각 텍스트 파일의 내용을 타임스탬프와 함께 하나의 파일로 병합

---

## 설치 및 준비

1. **Python 3.11 권장**  
   (Python 3.12 이상에서는 일부 오디오 라이브러리 호환성 문제가 있을 수 있습니다.)

2. **필수 패키지 설치**
   ```bash
   pip install faster-whisper
   ```

3. **ffmpeg 설치**
   - [ffmpeg 공식 사이트](https://ffmpeg.org/download.html)에서 다운로드
   - 설치 후 ffmpeg의 `bin` 폴더를 시스템 PATH에 추가

---

## 사용법

### 1. 오디오 → 텍스트 변환

```bash
python faster_whisper_batch.py
```
- `audio_files` 폴더 내 오디오 파일을 변환하여 `audio_files_txt` 폴더에 텍스트로 저장

### 2. 텍스트 파일 병합

```bash
python merge_txt_by_timestamp.py -i audio_files_txt -o merged.txt
```
- `audio_files_txt` 폴더 내 `*.txt` 파일을 타임스탬프 기준으로 병합하여 `merged.txt`로 저장

#### 하위 폴더까지 포함하려면
```bash
python merge_txt_by_timestamp.py -i audio_files_txt -o merged.txt -r
```

---

## 참고

- Whisper 모델 다운로드 및 캐시는 기본적으로 `~/.cache/huggingface/hub`에 저장됩니다.  
  권한 문제가 있을 경우 관리자 권한으로 실행하거나, 환경 변수 `HF_HOME`을 설정하세요.
- ffmpeg가 PATH에 없으면 변환이 실패합니다.

---

## 라이선스