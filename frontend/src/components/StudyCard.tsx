
import { useState } from "react";
import { Plus, CalendarDays } from "lucide-react";

import type { StudyTarget } from "../types/planner";
import { formatDuration } from "../utils/time";

interface StudyCardProps {
    target: StudyTarget;
    onLogStudy: (id: string, minutes: number) => void;
}

export default function StudyCard({
    target,
    onLogStudy,
}: StudyCardProps) {
    const [minutes, setMinutes] = useState("30");
    const [isLogging, setIsLogging] = useState(false);

    const progress =
        target.targetMinutes > 0
            ? Math.min(
                  100,
                  (target.studiedMinutes /
                      target.targetMinutes) * 100
              )
            : 100;

    const remaining = Math.max(
        0,
        target.targetMinutes - target.studiedMinutes
    );

    const validMinutes =
        Number.isInteger(Number(minutes)) &&
        Number(minutes) > 0;

    function handleLog() {
        if (!validMinutes) return;

        onLogStudy(target.id, Number(minutes));
        setIsLogging(false);
        setMinutes("30");
    }

    return (
        <article className="rounded-xl border border-slate-800 bg-slate-900 p-5">

            <div className="flex items-start justify-between gap-4">

                <div className="flex items-center gap-3">
                    <span
                        className="h-3 w-3 shrink-0 rounded-full"
                        style={{
                            backgroundColor: target.color,
                        }}
                    />

                    <div>
                        <h3 className="font-semibold">
                            {target.course}
                        </h3>
                        <p className="mt-1 text-sm text-slate-400">
                            {target.assessment}
                        </p>
                    </div>
                </div>

                <div className="text-right">
                    <p className="text-xl font-semibold">
                        {formatDuration(target.targetMinutes)}
                    </p>
                    <p className="text-xs text-slate-500">
                        Today's target
                    </p>
                </div>
            </div>

            <div className="mt-4 flex items-center gap-2 text-xs text-slate-400">
                <CalendarDays size={14} />
                Due {target.deadline}
            </div>

            <div
                role="progressbar"
                aria-label={`${target.course} study progress`}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={Math.round(progress)}
                className="mt-5 h-2 overflow-hidden rounded-full bg-slate-800"
            >
                <div
                    className="h-full rounded-full transition-all duration-300"
                    style={{
                        width: `${progress}%`,
                        backgroundColor: target.color,
                    }}
                />
            </div>

            <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
                <p className="text-sm text-slate-400">
                    {formatDuration(target.studiedMinutes)}
                    {" studied · "}
                    {formatDuration(remaining)}
                    {" remaining"}
                </p>

                <button
                    onClick={() => setIsLogging(!isLogging)}
                    className="flex cursor-pointer items-center gap-1 rounded-lg bg-indigo-500/10 px-3 py-2 text-sm text-indigo-300 hover:bg-indigo-500/20"
                >
                    <Plus size={15} />
                    Log study
                </button>
            </div>

            {isLogging && (
                <form
                    className="mt-4 flex flex-wrap items-end gap-3 border-t border-slate-800 pt-4"
                    onSubmit={(event) => {
                        event.preventDefault();
                        handleLog();
                    }}
                >
                    <label className="min-w-24 flex-1 text-xs text-slate-400">
                        Minutes studied
                        <input
                            type="number"
                            min="1"
                            step="1"
                            value={minutes}
                            onChange={(event) =>
                                setMinutes(event.target.value)
                            }
                            className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white outline-none focus:border-indigo-400"
                        />
                    </label>

                    <button
                        type="submit"
                        disabled={!validMinutes}
                        className="cursor-pointer rounded-lg bg-indigo-500 px-4 py-2 text-sm font-medium hover:bg-indigo-400 disabled:cursor-not-allowed disabled:opacity-40"
                    >
                        Save
                    </button>

                    <button
                        type="button"
                        onClick={() => setIsLogging(false)}
                        className="px-2 py-2 text-sm text-slate-400"
                    >
                        Cancel
                    </button>
                </form>
            )}
        </article>
    );
}
