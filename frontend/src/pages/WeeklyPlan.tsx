
import { useState } from "react";
import { CalendarDays, BookOpen, Clock } from "lucide-react";

import StatCard from "../components/StatCard";
import type { Assessment, WeeklyDay } from "../types/planner";
import { formatDuration, formatDate } from "../utils/time";

interface WeeklyPlanProps {
    days: WeeklyDay[];
    assessments: Assessment[];
}

export default function WeeklyPlan({
    days,
    assessments,
}: WeeklyPlanProps) {
    const [selectedIndex, setSelectedIndex] = useState(0);

    const totalAllocated = days.reduce(
        (sum, day) =>
            sum + day.allocations.reduce(
                (total, allocation) =>
                    total + allocation.minutes,
                0
            ),
        0
    );

    const totalCapacity = days.reduce(
        (sum, day) => sum + day.capacityMinutes,
        0
    );

    const maxCapacity = Math.max(
        1,
        ...days.map((day) => Math.max(
            day.capacityMinutes,
            day.allocations.reduce(
                (sum, allocation) => sum + allocation.minutes,
                0
            )
        ))
    );

    const selectedDay = days[selectedIndex];

    function getAssessment(id: string) {
        return assessments.find((item) => item.id === id);
    }

    return (
        <div className="mx-auto max-w-7xl">
            <header className="mb-8">
                <h2 className="text-3xl font-semibold">
                    Weekly plan
                </h2>

                <p className="mt-2 text-sm text-slate-400">
                    Understand your upcoming academic workload.
                </p>
            </header>

            <div className="grid gap-4 sm:grid-cols-3">
                <StatCard
                    label="Recommended study"
                    value={formatDuration(totalAllocated)}
                    icon={BookOpen}
                />

                <StatCard
                    label="Feasible capacity"
                    value={formatDuration(totalCapacity)}
                    icon={CalendarDays}
                    iconColor="text-emerald-400"
                />

                <StatCard
                    label="Unallocated capacity"
                    value={formatDuration(
                        Math.max(0, totalCapacity - totalAllocated)
                    )}
                    icon={Clock}
                    iconColor="text-amber-400"
                />
            </div>

            <section className="mt-6 rounded-xl border border-slate-800 bg-slate-900 p-5">
                <h3 className="text-lg font-semibold">
                    Workload distribution
                </h3>

                <p className="mt-1 text-xs text-slate-400">
                    Select a day to inspect its study targets.
                </p>

                <div className="mt-8 grid grid-cols-7 gap-2 sm:gap-4">
                    {days.map((day, index) => {
                        const allocated = day.allocations.reduce(
                            (sum, item) => sum + item.minutes,
                            0
                        );

                        return (
                            <button
                                key={day.date}
                                onClick={() => setSelectedIndex(index)}
                                aria-pressed={selectedIndex === index}
                                className={`min-w-0 cursor-pointer rounded-lg p-1 sm:p-3 ${
                                    selectedIndex === index
                                        ? "bg-indigo-500/10"
                                        : "hover:bg-slate-800"
                                }`}
                            >
                                <p className="mb-3 text-xs text-slate-300">
                                    {formatDuration(allocated)}
                                </p>

                                <div className="relative mx-auto h-40 w-full max-w-12">
                                    <div
                                        className="absolute bottom-0 w-full rounded-md bg-slate-800"
                                        style={{
                                            height: `${day.capacityMinutes / maxCapacity * 100}%`,
                                        }}
                                    />

                                    <div className="absolute bottom-0 flex w-full flex-col-reverse overflow-hidden rounded-md">
                                        {day.allocations.map((allocation) => (
                                            <div
                                                key={allocation.assessmentId}
                                                title={`${getAssessment(allocation.assessmentId)?.course ?? "Study"}: ${formatDuration(allocation.minutes)}`}
                                                style={{
                                                    height: `${allocation.minutes / maxCapacity * 160}px`,
                                                    backgroundColor:
                                                        getAssessment(allocation.assessmentId)?.color
                                                        ?? "#64748b",
                                                }}
                                            />
                                        ))}
                                    </div>
                                </div>

                                <p className="mt-3 text-xs text-slate-400">
                                    {new Date(
                                        `${day.date}T00:00:00`
                                    ).toLocaleDateString("en-CA", {
                                        weekday: "short",
                                    })}
                                </p>

                                <p className="mt-1 text-sm font-medium">
                                    {Number(day.date.slice(-2))}
                                </p>
                            </button>
                        );
                    })}
                </div>

                <div className="mt-6 flex flex-wrap gap-4">
                    {Array.from(
                        new Map(
                            assessments.map((item) => [
                                item.course,
                                item,
                            ])
                        ).values()
                    ).map((item) => (
                        <div
                            key={item.course}
                            className="flex items-center gap-2 text-xs text-slate-400"
                        >
                            <span
                                className="h-2.5 w-2.5 rounded-full"
                                style={{ backgroundColor: item.color }}
                            />
                            {item.course}
                        </div>
                    ))}
                </div>
            </section>

            {selectedDay && (
                <section className="mt-8">
                    <h3 className="mb-4 text-lg font-semibold">
                        {formatDate(selectedDay.date)}
                    </h3>

                    <div className="divide-y divide-slate-800 rounded-xl border border-slate-800 bg-slate-900">
                        {selectedDay.allocations.map((allocation) => {
                            const assessment = getAssessment(
                                allocation.assessmentId
                            );

                            return (
                                <div
                                    key={allocation.assessmentId}
                                    className="flex items-center justify-between gap-4 p-5"
                                >
                                    <div>
                                        <p className="font-medium">
                                            {assessment?.course ?? "Academic task"}
                                        </p>
                                        <p className="mt-1 text-sm text-slate-400">
                                            {assessment?.title}
                                        </p>
                                    </div>

                                    <p className="font-semibold">
                                        {formatDuration(allocation.minutes)}
                                    </p>
                                </div>
                            );
                        })}

                        {selectedDay.allocations.length === 0 && (
                            <p className="p-5 text-sm text-slate-400">
                                No study targets allocated for this day.
                            </p>
                        )}
                    </div>
                </section>
            )}
        </div>
    );
}
