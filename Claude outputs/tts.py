"""
소라고동 음성 출력(TTS) 기능

main.py에서는 speak(문장) 한 줄만 부르면 된다.
음성이 나오는 동안 화면이 멈추지 않도록 따로 스레드에서 실행한다.
"""

import threading

import pyttsx3


def _speak(text):
    """pyttsx3로 문장을 읽는다. (스레드 안에서 실행됨)"""
    try:
        engine = pyttsx3.init()

        engine.setProperty("rate", 185)
        engine.setProperty("volume", 1.0)

        # 한국어 목소리가 있으면 그걸로 바꾼다
        for voice in engine.getProperty("voices"):
            voice_info = (voice.name + " " + voice.id).lower()

            if ("korean" in voice_info or
                    "ko-kr" in voice_info or
                    "한국" in voice_info):
                engine.setProperty("voice", voice.id)
                break

        engine.say(text)
        engine.runAndWait()
        engine.stop()

    except Exception as e:
        print("음성 출력 오류:", e)


def speak(text):
    """문장을 음성으로 읽는다. 화면은 멈추지 않는다."""
    threading.Thread(target=_speak, args=(text,), daemon=True).start()
