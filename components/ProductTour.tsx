"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter, usePathname } from "next/navigation";
import { useI18n } from "@/lib/i18n";
import {
  tourSteps,
  TOUR_EVENT,
  TOUR_STORAGE_KEY,
} from "@/lib/tourSteps";
import {
  ChevronLeft,
  ChevronRight,
  X,
  Sparkles,
  Pause,
  Play,
} from "lucide-react";

const ACCENT_CLASSES: Record<string, { ring: string; dot: string; chip: string; bar: string }> = {
  lavender: {
    ring: "bg-lavender-300/40",
    dot: "bg-lavender-500",
    chip: "text-lavender-700 bg-lavender-100",
    bar: "bg-lavender-500",
  },
  gold: {
    ring: "bg-amber-300/40",
    dot: "bg-amber-500",
    chip: "text-amber-800 bg-amber-100",
    bar: "bg-amber-500",
  },
  emerald: {
    ring: "bg-emerald-300/40",
    dot: "bg-emerald-500",
    chip: "text-emerald-800 bg-emerald-100",
    bar: "bg-emerald-500",
  },
  navy: {
    ring: "bg-navy/30",
    dot: "bg-navy",
    chip: "text-navy bg-lavender-100",
    bar: "bg-navy",
  },
};

const AUTO_ADVANCE_MS = 9000;

export default function ProductTour() {
  const { lang } = useI18n();
  const router = useRouter();
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [step, setStep] = useState(0);
  const [autoplay, setAutoplay] = useState(false);
  const [renderKey, setRenderKey] = useState(0);

  const total = tourSteps.length;
  const current = tourSteps[step];

  const finish = useCallback(() => {
    setOpen(false);
    setAutoplay(false);
    try {
      localStorage.setItem(TOUR_STORAGE_KEY, new Date().toISOString());
    } catch {
      /* ignore */
    }
  }, []);

  const goTo = useCallback(
    (idx: number) => {
      const clamped = Math.max(0, Math.min(total - 1, idx));
      setStep(clamped);
      setRenderKey((k) => k + 1);
    },
    [total]
  );

  // Listen for global "start tour" event.
  useEffect(() => {
    const start = () => {
      setStep(0);
      setRenderKey((k) => k + 1);
      setOpen(true);
    };
    window.addEventListener(TOUR_EVENT, start);
    return () => window.removeEventListener(TOUR_EVENT, start);
  }, []);

  // Navigate to step's path when step changes (only if we're not already there).
  useEffect(() => {
    if (!open) return;
    const target = tourSteps[step]?.path;
    if (target && target !== pathname) {
      router.push(target);
    }
  }, [open, step, pathname, router]);

  // Autoplay timer.
  useEffect(() => {
    if (!open || !autoplay) return;
    const t = setTimeout(() => {
      if (step < total - 1) goTo(step + 1);
      else setAutoplay(false);
    }, AUTO_ADVANCE_MS);
    return () => clearTimeout(t);
  }, [open, autoplay, step, total, goTo]);

  // Keyboard navigation.
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") finish();
      if (e.key === "ArrowRight") goTo(step + 1);
      if (e.key === "ArrowLeft") goTo(step - 1);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, step, goTo, finish]);

  if (!open) return null;

  const accent = ACCENT_CLASSES[current.accent || "lavender"];
  const isFirst = step === 0;
  const isLast = step === total - 1;

  return (
    <>
      {/* Soft backdrop — does not block clicks behind the card */}
      <div
        className="fixed inset-0 z-[58] pointer-events-none bg-gradient-to-t from-navy/30 via-transparent to-transparent transition-opacity duration-500"
        aria-hidden
      />

      {/* Floating coach card (bottom-right on desktop, bottom-stretched on mobile) */}
      <div
        key={renderKey}
        className="tour-card-anim fixed z-[60] left-3 right-3 bottom-3 sm:left-auto sm:right-6 sm:bottom-6 sm:max-w-[420px] rounded-3xl bg-white/95 backdrop-blur-xl shadow-2xl ring-1 ring-lavender-100"
        role="dialog"
        aria-label="Tharwa Coach product tour"
      >
        {/* Top progress bar */}
        <div className="flex gap-1 px-6 pt-5">
          {tourSteps.map((_, i) => (
            <span
              key={i}
              className={`h-1 rounded-full flex-1 transition-all duration-500 ${
                i === step
                  ? accent.bar
                  : i < step
                  ? "bg-lavender-300"
                  : "bg-lavender-100"
              }`}
            />
          ))}
        </div>

        <div className="p-6 pt-4">
          {/* Header row */}
          <div className="flex items-start justify-between gap-3 mb-4">
            <div className="flex items-center gap-3 min-w-0">
              {/* Animated AI avatar */}
              <div className="relative w-12 h-12 shrink-0">
                <span
                  className={`absolute inset-0 rounded-full ${accent.ring} animate-ping`}
                />
                <span
                  className={`absolute inset-1 rounded-full ${accent.dot} flex items-center justify-center text-white shadow-md`}
                >
                  <Sparkles size={18} />
                </span>
              </div>
              <div className="min-w-0">
                <p
                  className={`text-[10px] font-bold uppercase tracking-widest px-2 py-0.5 rounded-full inline-block ${accent.chip}`}
                >
                  {lang === "ar" ? current.badge.ar : current.badge.en}
                </p>
                <p className="text-[11px] text-navy/50 mt-1">
                  {lang === "ar" ? "مرشد ثروة" : "Tharwa Coach"} ·{" "}
                  {step + 1} / {total}
                </p>
              </div>
            </div>
            <button
              onClick={finish}
              className="text-navy/40 hover:text-navy hover:bg-lavender-50 rounded-full p-1.5 transition shrink-0"
              aria-label={lang === "ar" ? "إغلاق الجولة" : "Close tour"}
            >
              <X size={18} />
            </button>
          </div>

          {/* Body — flips on step change via key+animation */}
          <div key={`body-${renderKey}`} className="tour-body-anim">
            <h3 className="text-xl sm:text-[22px] font-bold text-navy leading-tight mb-2">
              {lang === "ar" ? current.title.ar : current.title.en}
            </h3>
            <p className="text-sm text-navy/70 leading-relaxed">
              {lang === "ar" ? current.body.ar : current.body.en}
            </p>
          </div>

          {/* Controls */}
          <div className="flex items-center justify-between gap-2 mt-6">
            <div className="flex items-center gap-1">
              <button
                disabled={isFirst}
                onClick={() => goTo(step - 1)}
                className="flex items-center gap-1 px-2.5 py-2 text-sm font-semibold text-navy/70 hover:text-navy hover:bg-lavender-50 rounded-full disabled:opacity-30 disabled:hover:bg-transparent transition"
                aria-label="Previous step"
              >
                <ChevronLeft size={16} />
                <span className="hidden sm:inline">
                  {lang === "ar" ? "السابق" : "Back"}
                </span>
              </button>
              <button
                onClick={() => setAutoplay((a) => !a)}
                className="p-2 rounded-full text-navy/60 hover:text-navy hover:bg-lavender-50 transition"
                aria-label={autoplay ? "Pause autoplay" : "Play autoplay"}
                title={
                  autoplay
                    ? lang === "ar"
                      ? "إيقاف التشغيل التلقائي"
                      : "Pause autoplay"
                    : lang === "ar"
                    ? "تشغيل تلقائي"
                    : "Autoplay"
                }
              >
                {autoplay ? <Pause size={15} /> : <Play size={15} />}
              </button>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={finish}
                className="text-xs text-navy/50 hover:text-navy underline-offset-4 hover:underline transition"
              >
                {lang === "ar" ? "تخطّي" : "Skip tour"}
              </button>
              {isLast ? (
                <button
                  onClick={finish}
                  className="inline-flex items-center gap-1.5 px-4 py-2 text-sm font-semibold bg-lavender-500 text-white hover:bg-lavender-600 rounded-full shadow-sm transition"
                >
                  <Sparkles size={14} />
                  {lang === "ar" ? "ابدأ التجربة" : "Get started"}
                </button>
              ) : (
                <button
                  onClick={() => goTo(step + 1)}
                  className="inline-flex items-center gap-1 px-4 py-2 text-sm font-semibold bg-lavender-500 text-white hover:bg-lavender-600 rounded-full shadow-sm transition"
                >
                  <span>{lang === "ar" ? "التالي" : "Next"}</span>
                  <ChevronRight size={16} />
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
