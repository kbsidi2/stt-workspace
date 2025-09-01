import os
import sys
import time
import subprocess
from faster_whisper import WhisperModel

# ===== 설정 =====
INPUT_DIR = r"audio_files"          # 오디오 파일들이 들어 있는 폴더
OUTPUT_DIR = r"audio_files_txt"     # 변환된 텍스트를 저장할 폴더
MODEL_NAME = "large-v3"                # tiny/base/small/medium/large-v3 등 가능
LANG = "ko"   #None                         # "ko" 지정하면 한국어 고정, None이면 자동 감지
SKIP_IF_EXISTS = True
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg", ".wma"}

# GPU/CPU 설정
DEVICE = "cuda"            # RTX A2000 사용 → "cuda"
COMPUTE_TYPE = "float16"   # VRAM 여유 부족시 "int8_float16"로 변경

def list_audio_files(folder):
    for name in os.listdir(folder):
        if any(name.lower().endswith(ext) for ext in AUDIO_EXTS):
            yield os.path.join(folder, name)

def ensure_dir(path):
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)

def normalize_audio(input_path, output_path):
    # ffmpeg loudnorm 필터 사용 (ITU-R BS.1770 표준)
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", "16000",  # 샘플레이트 16kHz로 변환(Whisper 권장)
        output_path
    ]
    subprocess.run(cmd, check=True)

def transcribe_single_file(model, filepath, output_dir, lang=LANG):
    base = os.path.splitext(os.path.basename(filepath))[0]
    out_txt = os.path.join(output_dir, base + ".txt")

    if SKIP_IF_EXISTS and os.path.exists(out_txt):
        print(f"이미 존재 → 건너뜀: {out_txt}")
        return

    print(f"변환 시작: {filepath}")
    t0 = time.time()
    try:
        # 임시 노멀라이즈 파일 생성
        tmp_wav = f"{filepath}_normalized_tmp.wav"
        normalize_audio(filepath, tmp_wav)

        segments, info = model.transcribe(
            tmp_wav,
            language=lang,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500}
        )

        text = "".join(seg.text for seg in segments)

        with open(out_txt, "w", encoding="utf-8") as w:
            w.write(text)

        print(f"완료 → {out_txt}  (lang={info.language}, prob={info.language_probability:.2f}) "
              f"({time.time()-t0:.1f}s)")
    except Exception as e:
        print(f"실패: {e}")
        # 실패 로그 저장
        with open("fail_log.txt", "a", encoding="utf-8") as log:
            log.write(f"{filepath}: {e}\n")
    finally:
        # 임시 파일 삭제
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)

def main():
    ensure_dir(OUTPUT_DIR)

    print(f"[info] 모델 로드 중: {MODEL_NAME} on {DEVICE} ({COMPUTE_TYPE})")
    model = WhisperModel(MODEL_NAME, device=DEVICE, compute_type=COMPUTE_TYPE)

    # (선택) sample.wav 빠른 테스트
    sample_file = os.path.join(INPUT_DIR, "sample.wav")
    if os.path.exists(sample_file):
        print("\n=== 단일 파일(sample.wav) 테스트 ===")
        segments, info = model.transcribe(sample_file, vad_filter=True)
        text = "".join(seg.text for seg in segments)
        print("sample.wav 결과:\n", text, "\n")

    # 폴더 전체 일괄 변환
    files = list(list_audio_files(INPUT_DIR))
    if not files:
        print(f"[warn] 오디오 파일이 없습니다: {INPUT_DIR}")
        return

    print(f"\n=== 폴더 전체 변환 시작 (총 {len(files)}개) ===")
    start_all = time.time()

    for i, fpath in enumerate(sorted(files), 1):
        print(f"\n[{i}/{len(files)}]")
        transcribe_single_file(model, fpath, OUTPUT_DIR)

    print(f"\n[done] 전체 소요: {time.time()-start_all:.1f}s")

if __name__ == "__main__":
    main()
