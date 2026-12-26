
import {
    BookOpen,
    CalendarDays,
    CheckCircle,
    Clock,
    Sun,
} from "lucide-react";

import StatCard from "../components/StatCard";
import StudyCard from "../components/StudyCard";

import type { DailyPlan } from "../types/planner";
import { formatDuration, formatDate } from "../utils/time";

interface TodayProps {
    plan: DailyPlan;
    onLogStudy: (id: string, minutes: number) => void;
}

export default function Today({
    plan,
    onLogStudy,
}: TodayProps) {
    const totalTarget = plan.targets.reduce(
        (sum, target) => sum + target.targetMinutes,
        0
    );

    const totalStudied = plan.targets.reduce(
        (sum, target) => sum + target.studiedMinutes,
        0
    );

    const totalRemaining = plan.targets.reduce(
        (sum, target) =>
            sum +
            Math.max(
                0,
                target.targetMinutes - target.studiedMinutes
            ),
        0
    );

    const creditedProgress = totalTarget - totalRemaining;

    const progress =
        totalTarget > 0
            ? Math.round(
                  (creditedProgress / totalTarget) * 100
              )
            : 100;

    return (
        <div className="mx-auto max-w-7xl">

            <header className="mb-8">
                <p className="text-sm text-slate-400">
                    {formatDate(plan.date)}
                </p>

                <h2 className="mt-2 text-3xl font-semibold tracking-tight">
                    Today's plan
                </h2>

                <p className="mt-2 text-sm text-slate-400">
                    Know what to study. Decide when to study.
                </p>
            </header>

            <section className="grid grid-cols-2 gap-3 xl:grid-cols-4">

                <StatCard
                    label="Recommended study"
                    value={formatDuration(totalTarget)}
                    icon={BookOpen}
                    iconColor="text-indigo-400"
                />

                <StatCard
                    label="Available capacity"
                    value={formatDuration(plan.capacityMinutes)}
                    icon={CalendarDays}
                    iconColor="text-emerald-400"
                />

                <StatCard
                    label="Study logged"
                    value={formatDuration(totalStudied)}
                    icon={CheckCircle}
                    iconColor="text-emerald-400"
                />

                <StatCard
                    label="Target remaining"
                    value={formatDuration(totalRemaining)}
                    icon={Clock}
                    iconColor="text-amber-400"
                />
            </section>

            <section className="mt-6 rounded-xl border border-slate-800 bg-slate-900 p-5">

                <div className="flex items-center justify-between">
                    <h3 className="text-sm font-medium">
                        Daily target progress
                    </h3>

                    <span className="text-sm text-indigo-300">
                        {progress}%
                    </span>
                </div>

                <div
                    role="progressbar"
                    aria-label="Daily target progress"
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-valuenow={progress}
                    className="mt-4 h-2.5 overflow-hidden rounded-full bg-slate-800"
                >
                    <div
                        className="h-full rounded-full bg-indigo-500 transition-all duration-300"
                        style={{ width: `${progress}%` }}
                    />
                </div>

                <p className="mt-3 text-xs text-slate-400">
                    {formatDuration(creditedProgress)} of{" "}
                    {formatDuration(totalTarget)} in daily
                    study targets covered
                </p>
            </section>

            <div className="mt-8 grid items-start gap-6 xl:grid-cols-[1.6fr_1fr]">

                <section>
                    <div className="mb-4 flex items-center justify-between">
                        <h2 className="text-lg font-semibold">
                            Academic priorities
                        </h2>

                        <span className="text-xs text-slate-500">
                            {plan.targets.length} objectives
                        </span>
                    </div>

                    <div className="space-y-4">
                        {plan.targets.map((target) => (
                            <StudyCard
                                key={target.id}
                                target={target}
                                onLogStudy={onLogStudy}
                            />
                        ))}
                    </div>
                </section>

                <div className="space-y-6">

                    <section>
                        <h2 className="mb-4 text-lg font-semibold">
                            Today's commitments
                        </h2>

                        <div className="divide-y divide-slate-800 rounded-xl border border-slate-800 bg-slate-900">

                            {plan.commitments.map((commitment) => (
                                <div
                                    key={commitment.id}
                                    className="flex items-center gap-3 p-4"
                                >
                                    <CalendarDays
                                        size={18}
                                        className="shrink-0 text-slate-400"
                                    />

                                    <div>
                                        <p className="text-sm font-medium">
                                            {commitment.title}
                                        </p>

                                        <p className="mt-1 text-xs text-slate-400">
                                            {commitment.start}
                                            {" – "}
                                            {commitment.end}
                                        </p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </section>

                    <section>
                        <h2 className="mb-4 text-lg font-semibold">
                            Suggested study windows
                        </h2>

                        <div className="divide-y divide-slate-800 rounded-xl border border-slate-800 bg-slate-900">

                            {plan.suggestedWindows.map((window) => (
                                <div
                                    key={window.id}
                                    className="flex items-center gap-3 p-4"
                                >
                                    <Sun
                                        size={18}
                                        className="shrink-0 text-amber-400"
                                    />

                                    <div>
                                        <p className="text-sm font-medium">
                                            {window.label}
                                        </p>

                                        <p className="mt-1 text-xs text-slate-400">
                                            {window.start}
                                            {" – "}
                                            {window.end}
                                        </p>
                                    </div>
                                </div>
                            ))}
                        </div>

                        <p className="mt-3 text-xs leading-relaxed text-slate-500">
                            These are suggested availability
                            windows, not mandatory study
                            appointments. Remember to take
                            breaks.
                        </p>
                    </section>
                </div>
            </div>
        </div>
    );
}
