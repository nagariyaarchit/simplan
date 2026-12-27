
import { useState } from "react";
import { Plus, Check, Trash2 } from "lucide-react";

import type { Assessment } from "../types/planner";
import { formatDuration } from "../utils/time";

interface CoursesProps {
    assessments: Assessment[];
    onAdd: (assessment: Assessment) => void;
    onUpdate: (assessment: Assessment) => void;
    onDelete: (id: string) => void;
}

const colors = [
    "#818cf8",
    "#60a5fa",
    "#34d399",
    "#fbbf24",
    "#f472b6",
];

export default function Courses({
    assessments,
    onAdd,
    onUpdate,
    onDelete,
}: CoursesProps) {
    const [showForm, setShowForm] = useState(false);
    const [course, setCourse] = useState("");
    const [title, setTitle] = useState("");
    const [deadline, setDeadline] = useState("");
    const [hours, setHours] = useState("2");

    const [editingId, setEditingId] =
        useState<string | null>(null);

    const [remaining, setRemaining] = useState("");

    const inputClass =
        "mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-indigo-400 outline-none";

    function addAssessment() {
        const minutes = Math.round(Number(hours) * 60);

        if (
            !course.trim() ||
            !title.trim() ||
            !deadline ||
            !Number.isFinite(minutes) ||
            minutes <= 0
        ) return;

        const normalizedCourse = course.trim().toUpperCase();

        const existingCourse = assessments.find(
            (item) => item.course === normalizedCourse
        );

        onAdd({
            id: crypto.randomUUID(),
            course: normalizedCourse,
            title: title.trim(),
            deadline,
            estimatedMinutes: minutes,
            remainingMinutes: minutes,
            completed: false,
            color: existingCourse?.color ??
                colors[assessments.length % colors.length],
        });

        setCourse("");
        setTitle("");
        setDeadline("");
        setHours("2");
        setShowForm(false);
    }

    const courseNames = Array.from(
        new Set(assessments.map((item) => item.course))
    );

    const totalRemaining = assessments.reduce(
        (sum, item) => sum + item.remainingMinutes,
        0
    );

    return (
        <div className="mx-auto max-w-7xl">
            <header className="mb-8 flex flex-wrap items-center justify-between gap-4">
                <div>
                    <h2 className="text-3xl font-semibold">
                        Courses & assessments
                    </h2>

                    <p className="mt-2 text-sm text-slate-400">
                        Manage deadlines and remaining preparation.
                    </p>
                </div>

                <button
                    onClick={() => setShowForm(!showForm)}
                    className="flex cursor-pointer items-center gap-2 rounded-lg bg-indigo-500 px-4 py-2.5 text-sm font-medium hover:bg-indigo-400"
                >
                    <Plus size={18} />
                    Add assessment
                </button>
            </header>

            <div className="mb-6 rounded-xl border border-slate-800 bg-slate-900 p-5">
                <p className="text-sm text-slate-400">
                    Total estimated preparation remaining
                </p>
                <p className="mt-2 text-3xl font-semibold">
                    {formatDuration(totalRemaining)}
                </p>
            </div>

            {showForm && (
                <form
                    onSubmit={(event) => {
                        event.preventDefault();
                        addAssessment();
                    }}
                    className="mb-8 rounded-xl border border-slate-800 bg-slate-900 p-5"
                >
                    <h3 className="mb-5 font-semibold">
                        New assessment
                    </h3>

                    <div className="grid gap-4 sm:grid-cols-2">
                        <label className="text-sm text-slate-400">
                            Course code
                            <input
                                required
                                value={course}
                                onChange={(event) =>
                                    setCourse(event.target.value)
                                }
                                placeholder="MATH 237"
                                className={inputClass}
                            />
                        </label>

                        <label className="text-sm text-slate-400">
                            Assessment title
                            <input
                                required
                                value={title}
                                onChange={(event) =>
                                    setTitle(event.target.value)
                                }
                                placeholder="Midterm 1"
                                className={inputClass}
                            />
                        </label>

                        <label className="text-sm text-slate-400">
                            Deadline
                            <input
                                required
                                type="datetime-local"
                                value={deadline}
                                onChange={(event) =>
                                    setDeadline(event.target.value)
                                }
                                className={inputClass}
                            />
                        </label>

                        <label className="text-sm text-slate-400">
                            Estimated preparation (hours)
                            <input
                                required
                                type="number"
                                min="0.25"
                                step="0.25"
                                value={hours}
                                onChange={(event) =>
                                    setHours(event.target.value)
                                }
                                className={inputClass}
                            />
                        </label>
                    </div>

                    <div className="mt-5 flex gap-3">
                        <button
                            type="submit"
                            className="rounded-lg bg-indigo-500 px-4 py-2 text-sm font-medium"
                        >
                            Save assessment
                        </button>

                        <button
                            type="button"
                            onClick={() => setShowForm(false)}
                            className="px-4 py-2 text-sm text-slate-400"
                        >
                            Cancel
                        </button>
                    </div>
                </form>
            )}

            <div className="space-y-8">
                {courseNames.map((name) => (
                    <section key={name}>
                        <h3 className="mb-4 text-lg font-semibold">
                            {name}
                        </h3>

                        <div className="space-y-3">
                            {assessments
                                .filter((item) => item.course === name)
                                .map((item) => (
                                    <article
                                        key={item.id}
                                        className="rounded-xl border border-slate-800 bg-slate-900 p-5"
                                    >
                                        <div className="flex items-start justify-between gap-4">
                                            <div>
                                                <h4 className="font-medium">
                                                    {item.title}
                                                </h4>

                                                <p className="mt-1 text-xs text-slate-400">
                                                    Due {new Date(item.deadline).toLocaleString("en-CA")}
                                                </p>
                                            </div>

                                            <span className={`text-xs ${
                                                item.completed
                                                    ? "text-emerald-400"
                                                    : "text-slate-400"
                                            }`}>
                                                {item.completed
                                                    ? "Preparation complete"
                                                    : "In progress"}
                                            </span>
                                        </div>

                                        <div className="mt-5 grid grid-cols-2 gap-4">
                                            <div>
                                                <p className="text-xs text-slate-400">
                                                    Original estimate
                                                </p>
                                                <p className="mt-1 font-semibold">
                                                    {formatDuration(item.estimatedMinutes)}
                                                </p>
                                            </div>

                                            <div>
                                                <p className="text-xs text-slate-400">
                                                    Remaining preparation
                                                </p>
                                                <p className="mt-1 font-semibold">
                                                    {formatDuration(item.remainingMinutes)}
                                                </p>
                                            </div>
                                        </div>

                                        <div className="mt-5 flex flex-wrap gap-3">
                                            <button
                                                onClick={() => {
                                                    setEditingId(item.id);
                                                    setRemaining(
                                                        String(item.remainingMinutes)
                                                    );
                                                }}
                                                className="rounded-lg bg-slate-800 px-3 py-2 text-xs text-slate-200"
                                            >
                                                Update estimate
                                            </button>

                                            {!item.completed && (
                                                <button
                                                    onClick={() =>
                                                        onUpdate({
                                                            ...item,
                                                            remainingMinutes: 0,
                                                            completed: true,
                                                        })
                                                    }
                                                    className="flex items-center gap-2 rounded-lg bg-emerald-500/10 px-3 py-2 text-xs text-emerald-400"
                                                >
                                                    <Check size={14} />
                                                    Complete
                                                </button>
                                            )}

                                            <button
                                                aria-label={`Delete ${item.title}`}
                                                onClick={() => {
                                                    if (window.confirm(
                                                        `Delete ${item.course}: ${item.title}?`
                                                    )) {
                                                        onDelete(item.id);
                                                    }
                                                }}
                                                className="ml-auto rounded-lg p-2 text-slate-500 hover:bg-red-500/10 hover:text-red-400"
                                            >
                                                <Trash2 size={16} />
                                            </button>
                                        </div>

                                        {editingId === item.id && (
                                            <form
                                                onSubmit={(event) => {
                                                    event.preventDefault();

                                                    const value = Number(remaining);

                                                    if (
                                                        remaining.trim() === "" ||
                                                        !Number.isInteger(value) ||
                                                        value < 0
                                                    ) return;

                                                    onUpdate({
                                                        ...item,
                                                        remainingMinutes: value,
                                                        completed: value === 0,
                                                    });

                                                    setEditingId(null);
                                                }}
                                                className="mt-4 flex flex-wrap items-end gap-3 border-t border-slate-800 pt-4"
                                            >
                                                <label className="flex-1 text-xs text-slate-400">
                                                    Remaining preparation (minutes)
                                                    <input
                                                        required
                                                        type="number"
                                                        min="0"
                                                        step="1"
                                                        value={remaining}
                                                        onChange={(event) =>
                                                            setRemaining(event.target.value)
                                                        }
                                                        className={inputClass}
                                                    />
                                                </label>

                                                <button
                                                    type="submit"
                                                    className="rounded-lg bg-indigo-500 px-4 py-2 text-sm"
                                                >
                                                    Save
                                                </button>

                                                <button
                                                    type="button"
                                                    onClick={() => setEditingId(null)}
                                                    className="px-3 py-2 text-sm text-slate-400"
                                                >
                                                    Cancel
                                                </button>
                                            </form>
                                        )}
                                    </article>
                                ))}
                        </div>
                    </section>
                ))}

                {assessments.length === 0 && (
                    <p className="text-sm text-slate-400">
                        No assessments yet. Add one to get started.
                    </p>
                )}
            </div>
        </div>
    );
}
