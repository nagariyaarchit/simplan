
import { useState } from "react";
import { CalendarDays, Save } from "lucide-react";

import type { StudyPreferences } from "../types/planner";
import { formatDuration } from "../utils/time";

interface SettingsProps {
    preferences: StudyPreferences;
    onSave: (preferences: StudyPreferences) => void;
}

const weekdays = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
];

export default function Settings({
    preferences,
    onSave,
}: SettingsProps) {
    const [draft, setDraft] = useState<StudyPreferences>({
        ...preferences,
        dailyLimits: [...preferences.dailyLimits],
    });

    const [saved, setSaved] = useState(false);

    function update<K extends keyof StudyPreferences>(
        key: K,
        value: StudyPreferences[K]
    ) {
        setDraft((previous) => ({
            ...previous,
            [key]: value,
        }));

        setSaved(false);
    }

    const valid =
        draft.earliestStart < draft.latestFinish &&
        Number.isInteger(draft.maxContinuousMinutes) &&
        draft.maxContinuousMinutes >= 15 &&
        Number.isInteger(draft.breakMinutes) &&
        draft.breakMinutes >= 0;

    const inputClass =
        "mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white outline-none focus:border-indigo-400";

    return (
        <div className="mx-auto max-w-4xl">
            <header className="mb-8">
                <h2 className="text-3xl font-semibold">
                    Settings
                </h2>

                <p className="mt-2 text-sm text-slate-400">
                    Configure how SimPlan plans your academic workload.
                </p>
            </header>

            <form
                className="space-y-6"
                onSubmit={(event) => {
                    event.preventDefault();

                    if (!valid) return;

                    onSave(draft);
                    setSaved(true);
                }}
            >
                <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                    <h3 className="text-lg font-semibold">
                        Daily study limits
                    </h3>

                    <p className="mt-2 text-sm text-slate-400">
                        Maximum actual study time per day.
                        SimPlan may recommend less.
                    </p>

                    <div className="mt-6 space-y-5">
                        {weekdays.map((day, index) => (
                            <label
                                key={day}
                                className="flex items-center gap-4"
                            >
                                <span className="w-24 text-sm">
                                    {day}
                                </span>

                                <input
                                    type="range"
                                    min="0"
                                    max="600"
                                    step="15"
                                    value={draft.dailyLimits[index]}
                                    onChange={(event) =>
                                        update(
                                            "dailyLimits",
                                            draft.dailyLimits.map(
                                                (value, i) =>
                                                    i === index
                                                        ? Number(event.target.value)
                                                        : value
                                            )
                                        )
                                    }
                                    className="min-w-0 flex-1 accent-indigo-500"
                                />

                                <span className="w-16 text-right text-sm">
                                    {formatDuration(
                                        draft.dailyLimits[index]
                                    )}
                                </span>
                            </label>
                        ))}
                    </div>
                </section>

                <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                    <h3 className="text-lg font-semibold">
                        Study availability
                    </h3>

                    <div className="mt-5 grid gap-4 sm:grid-cols-2">
                        <label className="text-sm text-slate-400">
                            Earliest study time
                            <input
                                required
                                type="time"
                                value={draft.earliestStart}
                                onChange={(event) =>
                                    update("earliestStart", event.target.value)
                                }
                                className={inputClass}
                            />
                        </label>

                        <label className="text-sm text-slate-400">
                            Latest study time
                            <input
                                required
                                type="time"
                                value={draft.latestFinish}
                                onChange={(event) =>
                                    update("latestFinish", event.target.value)
                                }
                                className={inputClass}
                            />
                        </label>
                    </div>

                    <label className="mt-5 block text-sm text-slate-400">
                        Preferred study period
                        <select
                            value={draft.preferredPeriod}
                            onChange={(event) =>
                                update(
                                    "preferredPeriod",
                                    event.target.value as StudyPreferences["preferredPeriod"]
                                )
                            }
                            className={inputClass}
                        >
                            <option value="none">No preference</option>
                            <option value="morning">Morning</option>
                            <option value="afternoon">Afternoon</option>
                            <option value="evening">Evening</option>
                        </select>
                    </label>

                    <p className="mt-3 text-xs text-slate-500">
                        Preferred periods are flexible preferences,
                        not mandatory study appointments.
                    </p>
                </section>

                <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                    <h3 className="text-lg font-semibold">
                        Study and rest
                    </h3>

                    <div className="mt-5 grid gap-4 sm:grid-cols-2">
                        <label className="text-sm text-slate-400">
                            Maximum continuous study (minutes)
                            <input
                                required
                                type="number"
                                min="15"
                                step="15"
                                value={draft.maxContinuousMinutes}
                                onChange={(event) =>
                                    update(
                                        "maxContinuousMinutes",
                                        Number(event.target.value)
                                    )
                                }
                                className={inputClass}
                            />
                        </label>

                        <label className="text-sm text-slate-400">
                            Minimum break (minutes)
                            <input
                                required
                                type="number"
                                min="0"
                                step="15"
                                value={draft.breakMinutes}
                                onChange={(event) =>
                                    update(
                                        "breakMinutes",
                                        Number(event.target.value)
                                    )
                                }
                                className={inputClass}
                            />
                        </label>
                    </div>
                </section>

                <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                    <div className="flex items-center gap-3">
                        <CalendarDays className="text-indigo-400" />
                        <h3 className="font-semibold">
                            Google Calendar
                        </h3>
                    </div>

                    <p className="mt-3 text-sm text-slate-400">
                        Calendar integration will retrieve existing
                        commitments through the Python backend.
                    </p>

                    <p className="mt-2 text-xs text-slate-500">
                        Backend connection pending.
                    </p>
                </section>

                {!valid && (
                    <p className="text-sm text-red-400">
                        Please check your study availability
                        and break settings.
                    </p>
                )}

                <div className="flex items-center gap-4">
                    <button
                        type="submit"
                        disabled={!valid}
                        className="flex cursor-pointer items-center gap-2 rounded-lg bg-indigo-500 px-5 py-3 text-sm font-medium disabled:opacity-40"
                    >
                        <Save size={17} />
                        Save preferences
                    </button>

                    {saved && (
                        <p className="text-sm text-emerald-400">
                            Saved for this session.
                        </p>
                    )}
                </div>
            </form>
        </div>
    );
}
