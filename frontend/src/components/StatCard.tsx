
import type { LucideIcon } from "lucide-react";

interface StatCardProps {
    label: string;
    value: string;
    icon: LucideIcon;
    iconColor?: string;
    description?: string;
}

export default function StatCard({
    label,
    value,
    icon: Icon,
    iconColor = "text-indigo-400",
    description,
}: StatCardProps) {
    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">

            <Icon
                size={22}
                className={`mb-4 ${iconColor}`}
            />

            <p className="text-sm text-slate-400">
                {label}
            </p>

            <h3 className="mt-2 text-3xl font-semibold tracking-tight">
                {value}
            </h3>

            {description && (
                <p className="mt-2 text-xs text-slate-500">
                    {description}
                </p>
            )}
        </div>
    );
}
