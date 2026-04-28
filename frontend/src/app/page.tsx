"use client";

import { useState } from "react";
import { Search, Link as LinkIcon, AlertCircle, Loader2 } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { AnalysisResult } from "@/components/features/AnalysisResult";

export default function Home() {
  const [inputVal, setInputVal] = useState("");
  const [isUrl, setIsUrl] = useState(true);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  // Auto-detect if input is URL
  const handleInputChange = (e: React.ChangeEvent<HTMLTextAreaElement | HTMLInputElement>) => {
    const val = e.target.value;
    setInputVal(val);

    if (val.trim() === "") {
      setIsUrl(true);
      return;
    }

    try {
      new URL(val);
      setIsUrl(true);
    } catch {
      if (val.includes("amazon.") || val.includes("flipkart.") || val.startsWith("http")) {
        setIsUrl(true);
      } else {
        setIsUrl(false);
      }
    }
  };

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputVal.trim()) return;

    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const payload = isUrl ? { url: inputVal } : { text: inputVal };
      const response = await fetch("http://localhost:8000/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Analysis failed");
      }

      setResult(data);
    } catch (err: any) {
      setError(err.message || "An unexpected error occurred");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="flex-1 flex flex-col items-center justify-center p-6 md:p-24 relative overflow-hidden">
      {/* Background decoration */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-primary/20 blur-[120px] -z-10" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-primary/20 blur-[120px] -z-10" />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="text-center max-w-3xl mb-12"
      >
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 text-primary text-sm font-medium mb-6">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-primary"></span>
          </span>
          AI-Powered Review Analysis
        </div>

        <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-6 bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text text-transparent">
          Shop with <span className="text-primary">Confidence</span>
        </h1>
        <p className="text-lg md:text-xl text-slate-500 dark:text-slate-400 max-w-2xl mx-auto">
          Don't let fake reviews trick you. Paste an Amazon product link or raw review text to instantly get the honest truth score, real pros & cons, and a definitive buy recommendation.
        </p>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="w-full max-w-2xl glass-card p-2 relative z-10"
      >
        <form onSubmit={handleAnalyze} className="flex flex-col gap-2">
          <div className="relative flex items-center bg-background rounded-xl overflow-hidden border focus-within:ring-2 focus-within:ring-primary/50 transition-all p-2">
            <div className="pl-3 pr-2 text-slate-400">
              {isUrl ? <LinkIcon size={20} /> : <AlertCircle size={20} />}
            </div>

            {isUrl ? (
              <input
                type="text"
                value={inputVal}
                onChange={handleInputChange}
                placeholder="Paste Amazon or Flipkart product URL..."
                className="w-full h-14 bg-transparent border-none outline-none text-base md:text-lg placeholder:text-slate-400"
              />
            ) : (
              <textarea
                value={inputVal}
                onChange={handleInputChange}
                placeholder="Paste product review text here..."
                className="w-full h-32 bg-transparent border-none outline-none text-base py-3 resize-none placeholder:text-slate-400"
              />
            )}

            <button
              type="submit"
              disabled={isLoading || !inputVal.trim()}
              className="absolute right-3 md:relative md:right-0 h-12 px-6 bg-primary hover:bg-primary/90 text-white rounded-lg font-medium transition-all flex items-center gap-2 justify-center shadow-lg shadow-primary/25 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? (
                <>
                  <Loader2 size={18} className="animate-spin" />
                  <span className="hidden md:inline">Analyzing...</span>
                </>
              ) : (
                <>
                  <span className="hidden md:inline">Analyze</span>
                  <Search size={18} />
                </>
              )}
            </button>
          </div>

          <div className="px-4 py-2 flex justify-between items-center text-xs text-slate-500">
            <span>
              {isUrl ? "Analyzing URLs automatically" : "Analyzing manual text"}
            </span>
            <span>Takes ~10 seconds</span>
          </div>
        </form>
      </motion.div>

      {error && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-8 text-red-500 bg-red-500/10 px-6 py-4 rounded-xl border border-red-500/20 w-full max-w-2xl text-center"
        >
          {error}
        </motion.div>
      )}

      {result ? (
        <div className="mt-16 w-full max-w-5xl">
          <AnalysisResult data={result} />
        </div>
      ) : (
        <div className="mt-24 grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl w-full text-center">
          {[
            { title: "Fake Detection", desc: "Filters out generic and suspicious 5-star bots.", icon: "🕵️" },
            { title: "Sentiment Breakdown", desc: "Categorizes real user sentiment into positive and negative.", icon: "📊" },
            { title: "Bottom-line Summary", desc: "Generates a clean paragraph of the actual product quality.", icon: "✨" }
          ].map((feature, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.4 + i * 0.1 }}
              className="flex flex-col items-center gap-3"
            >
              <div className="w-12 h-12 rounded-2xl bg-primary/10 flex items-center justify-center text-2xl border border-primary/20">
                {feature.icon}
              </div>
              <h3 className="font-semibold text-lg">{feature.title}</h3>
              <p className="text-slate-500 dark:text-slate-400 text-sm leading-relaxed">{feature.desc}</p>
            </motion.div>
          ))}
        </div>
      )}
    </main>
  );
}
