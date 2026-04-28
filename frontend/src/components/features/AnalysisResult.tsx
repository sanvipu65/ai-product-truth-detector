import { motion } from "framer-motion";
import { ThumbsUp, ThumbsDown, ShieldCheck, ShieldAlert, CheckCircle2, XCircle } from "lucide-react";
import { CircularScore } from "@/components/ui/charts/CircularScore";
import { SentimentChart } from "@/components/ui/charts/SentimentChart";

interface AnalysisResultProps {
    data: {
        product_name: string;
        truth_score: number;
        average_rating?: number;
        fake_review_percentage: number;
        sentiment_distribution: {
            positive: number;
            negative: number;
            neutral: number;
        };
        summary: string;
        pros: string[];
        cons: string[];
        recommendation: string;
    };
}

export function AnalysisResult({ data }: AnalysisResultProps) {
    const isRecommended = data.recommendation.toLowerCase().includes("buy") && !data.recommendation.toLowerCase().includes("caution");
    const isCaution = data.recommendation.toLowerCase().includes("caution");

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="w-full max-w-5xl mx-auto space-y-8"
        >
            <div className="flex flex-col md:flex-row gap-6 items-start justify-between bg-surface border rounded-3xl p-6 md:p-8 shadow-sm">
                <div className="flex-1 space-y-4">
                    <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-100 dark:bg-slate-800 text-sm font-medium">
                        <ShieldCheck size={16} className="text-primary" />
                        Analysis Complete
                    </div>
                    <h2 className="text-2xl md:text-3xl font-bold line-clamp-2">{data.product_name}</h2>

                    <div className="prose dark:prose-invert max-w-none text-slate-600 dark:text-slate-300">
                        <p className="leading-relaxed">{data.summary}</p>
                    </div>

                    <div className="flex flex-wrap gap-3 mt-4">
                        <div className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl font-medium ${isRecommended ? "bg-success/10 text-success" :
                            isCaution ? "bg-warning/10 text-warning" :
                                "bg-danger/10 text-danger"
                            }`}>
                            {isRecommended ? <CheckCircle2 size={20} /> : <XCircle size={20} />}
                            Recommendation: {data.recommendation}
                        </div>
                        {data.average_rating !== undefined && data.average_rating > 0 && (
                            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-xl font-medium bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                                ⭐ Product Rating: {data.average_rating.toFixed(1)} / 5.0
                            </div>
                        )}
                    </div>
                </div>

                <div className="flex flex-col items-center justify-center p-6 bg-white dark:bg-slate-900 rounded-2xl border shadow-sm min-w-[240px]">
                    <h3 className="font-semibold text-slate-500 dark:text-slate-400 mb-6 uppercase tracking-wider text-sm">Truth Score</h3>
                    <CircularScore score={data.truth_score} />
                    <div className="mt-6 text-center text-sm text-slate-500">
                        <span className="font-medium text-foreground">{data.fake_review_percentage.toFixed(1)}%</span> estimated fake reviews
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="md:col-span-2 grid grid-cols-1 sm:grid-cols-2 gap-6">
                    <div className="bg-surface border rounded-3xl p-6 shadow-sm">
                        <div className="flex items-center gap-2 mb-6">
                            <div className="p-2 bg-success/10 rounded-lg text-success">
                                <ThumbsUp size={20} />
                            </div>
                            <h3 className="font-semibold text-lg">Why to buy</h3>
                        </div>
                        <ul className="space-y-3">
                            {data.pros.length > 0 ? data.pros.map((pro, i) => (
                                <li key={i} className="flex items-start gap-3 text-slate-600 dark:text-slate-300 text-sm">
                                    <CheckCircle2 size={16} className="text-success shrink-0 mt-0.5" />
                                    <span>{pro}</span>
                                </li>
                            )) : <li className="text-slate-400 text-sm">No significant pros detected.</li>}
                        </ul>
                    </div>

                    <div className="bg-surface border rounded-3xl p-6 shadow-sm">
                        <div className="flex items-center gap-2 mb-6">
                            <div className="p-2 bg-danger/10 rounded-lg text-danger">
                                <ThumbsDown size={20} />
                            </div>
                            <h3 className="font-semibold text-lg">Why not to buy</h3>
                        </div>
                        <ul className="space-y-3">
                            {data.cons.length > 0 ? data.cons.map((con, i) => (
                                <li key={i} className="flex items-start gap-3 text-slate-600 dark:text-slate-300 text-sm">
                                    <XCircle size={16} className="text-danger shrink-0 mt-0.5" />
                                    <span>{con}</span>
                                </li>
                            )) : <li className="text-slate-400 text-sm">No significant cons detected.</li>}
                        </ul>
                    </div>
                </div>

                <div className="bg-surface border rounded-3xl p-6 shadow-sm">
                    <h3 className="font-semibold text-lg mb-2">Real Sentiment</h3>
                    <p className="text-sm text-slate-500 dark:text-slate-400 mb-6">Distribution among authentic reviews</p>
                    <SentimentChart data={data.sentiment_distribution} />
                </div>
            </div>
        </motion.div>
    );
}
