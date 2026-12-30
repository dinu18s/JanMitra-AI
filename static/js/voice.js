/* AI for Citizen - Multilingual Voice STT, Noise Monitor, and TTS Engine */
(function () {
  const LOCALE_MAP = {
    en: "en-IN",
    te: "te-IN",
    hi: "hi-IN",
    ta: "ta-IN",
    kn: "kn-IN",
    ml: "ml-IN",
    mr: "mr-IN",
    bn: "bn-IN",
  };

  window.AFCVoice = {
    recognition: null,
    isRecording: false,
    audioCtx: null,
    stream: null,
    meterInterval: null,
    lastSpokenText: "",
    lastLang: "en",

    getLocale(langCode) {
      return LOCALE_MAP[langCode] || "en-IN";
    },

    isSTTSupported() {
      return Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
    },

    async startNoiseMonitor(onLevel) {
      try {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return;
        this.stream = await navigator.mediaDevices.getUserMedia({
          audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
        });
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (!AudioContext) return;
        this.audioCtx = new AudioContext();
        const src = this.audioCtx.createMediaStreamSource(this.stream);
        const analyser = this.audioCtx.createAnalyser();
        analyser.fftSize = 256;
        src.connect(analyser);
        const data = new Uint8Array(analyser.frequencyBinCount);
        this.meterInterval = setInterval(() => {
          analyser.getByteFrequencyData(data);
          const avg = data.reduce((a, b) => a + b, 0) / data.length;
          if (onLevel) onLevel(Math.min(100, Math.round((avg / 128) * 100)));
        }, 120);
      } catch (_err) {
        // Microphone permission denied or unavailable; SpeechRecognition handles its own fallback
      }
    },

    stopNoiseMonitor() {
      if (this.meterInterval) {
        clearInterval(this.meterInterval);
        this.meterInterval = null;
      }
      if (this.stream) {
        this.stream.getTracks().forEach((t) => t.stop());
        this.stream = null;
      }
      if (this.audioCtx) {
        this.audioCtx.close().catch(() => {});
        this.audioCtx = null;
      }
    },

    startListening({ langCode, onStatus, onResult, onError, onNoiseLevel }) {
      const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SR) {
        if (onError) onError("Browser speech recognition is unavailable here. Please type or use Chrome/Edge.");
        return;
      }
      if (this.isRecording && this.recognition) {
        this.stopListening();
        return;
      }

      const rec = new SR();
      rec.lang = this.getLocale(langCode);
      rec.interimResults = true;
      rec.maxAlternatives = 1;
      rec.continuous = false;
      this.recognition = rec;
      this.isRecording = true;

      if (onStatus) onStatus("listening", `Listening in ${rec.lang}...`);
      this.startNoiseMonitor(onNoiseLevel);

      rec.onresult = (event) => {
        const res = event.results[event.results.length - 1];
        const transcript = res[0]?.transcript || "";
        const confidence = typeof res[0]?.confidence === "number" ? res[0].confidence : 0.85;
        if (onResult) onResult({ transcript, confidence, isFinal: res.isFinal });
      };

      rec.onerror = (event) => {
        this.isRecording = false;
        this.stopNoiseMonitor();
        if (onError) onError(`Voice input error (${event.error}). You can edit or type your message.`);
      };

      rec.onend = () => {
        this.isRecording = false;
        this.stopNoiseMonitor();
        if (onStatus) onStatus("idle", "Ready");
      };

      rec.start();
    },

    stopListening() {
      if (this.recognition && this.isRecording) {
        this.recognition.stop();
      }
      this.isRecording = false;
      this.stopNoiseMonitor();
    },

    speak(text, langCode) {
      if (!("speechSynthesis" in window) || !text) return;
      window.speechSynthesis.cancel();
      const clean = text.replace(/[*_`#]/g, "");
      this.lastSpokenText = clean;
      this.lastLang = langCode || "en";
      const utter = new SpeechSynthesisUtterance(clean);
      const targetLocale = this.getLocale(langCode);
      utter.lang = targetLocale;
      const voices = window.speechSynthesis.getVoices();
      const matched = voices.find((v) => v.lang.toLowerCase().startsWith(targetLocale.toLowerCase()))
        || voices.find((v) => v.lang.toLowerCase().startsWith((langCode || "en").toLowerCase()));
      if (matched) utter.voice = matched;
      utter.rate = 0.96;
      window.speechSynthesis.speak(utter);
    },

    stopSpeaking() {
      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    },

    replay() {
      if (this.lastSpokenText) {
        this.speak(this.lastSpokenText, this.lastLang);
      }
    },
  };
})();
