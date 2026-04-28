import { motion } from "framer-motion";

interface CircularScoreProps {
    score: number;
}

export function CircularScore({ score }: CircularScoreProps) {
    const radius = 60;
    const circumference = 2 * Math.PI * radius;
    // Score is out of 10.
    const strokeDashoffset = circumference - (score / 10) * circumference;

    let colorClass = "text-danger"; // 1-3
    let bgClass = "bg-danger/10";
    if (score >= 7) {
        colorClass = "text-success"; // 7-10
        bgClass = "bg-success/10";
    } else if (score >= 4) {
        colorClass = "text-warning"; // 4-6
        bgClass = "bg-warning/10";
    }

    return (
        <div className="relative flex items-center justify-center">
            {/* Background circle */}
            <svg className="w-40 h-40 transform -rotate-90">
                <circle
                    cx="80"
                    cy="80"
                    r={radius}
                    stroke="currentColor"
                    strokeWidth="12"
                    fill="transparent"
                    className="text-slate-200 dark:text-slate-800"
                />
                {/* Progress circle */}
                <motion.circle
                    cx="80"
                    cy="80"
                    r={radius}
                    stroke="currentColor"
                    strokeWidth="12"
                    fill="transparent"
                    strokeDasharray={circumference}
                    initial={{ strokeDashoffset: circumference }}
                    animate={{ strokeDashoffset }}
                    transition={{ duration: 1.5, ease: "easeOut" }}
                    className={colorClass}
                    strokeLinecap="round"
                />
            </svg>
            {/* Score text */}
            <div className={`absolute inset-0 flex flex-col items-center justify-center rounded-full w-28 h-28 m-auto ${bgClass}`}>
                <span className={`text-4xl font-bold ${colorClass}`}>{score.toFixed(1)}</span>
                <span className="text-xs text-slate-500 font-medium">/ 10</span>
            </div>
        </div>
    );
}
