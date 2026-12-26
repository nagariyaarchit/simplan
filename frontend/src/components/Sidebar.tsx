
import {
    House,
    CalendarDays,
    BookOpen,
    Settings,
    Layers,
} from "lucide-react";

import type { Page } from "../types/planner";

interface SidebarProps {
    activePage: Page;
    onNavigate: (page: Page) => void;
}

const navigation = [
    { name: "Today", icon: House },
    { name: "Weekly Plan", icon: CalendarDays },
    { name: "Courses", icon: BookOpen },
    { name: "Settings", icon: Settings },
] as const;

export default function Sidebar({
    activePage,
    onNavigate,
}: SidebarProps) {
    return (
        <aside className="flex w-full shrink-0 flex-col border-b border-slate-800 bg-slate-950 p-4 md:min-h-screen md:w-60 md:border-b-0 md:border-r md:p-5">

            <div className="mb-6 flex items-center gap-3 md:mb-10">
                <div className="rounded-xl bg-indigo-500 p-2.5">
                    <Layers size={22} />
                </div>

                <div>
                    <h1 className="text-xl font-bold">
                        SimPlan
                    </h1>
                    <p className="text-xs text-slate-400">
                        Academic workspace
                    </p>
                </div>
            </div>

            <nav className="grid grid-cols-2 gap-2 md:flex md:flex-col">
                {navigation.map(({ name, icon: Icon }) => (
                    <button
                        key={name}
                        onClick={() => onNavigate(name)}
                        aria-current={
                            activePage === name ? "page" : undefined
                        }
                        className={`flex cursor-pointer items-center gap-3 rounded-lg px-3 py-3 text-left text-sm transition-colors ${
                            activePage === name
                                ? "bg-indigo-500/15 text-indigo-300"
                                : "text-slate-400 hover:bg-slate-800 hover:text-white"
                        }`}
                    >
                        <Icon size={19} />
                        {name}
                    </button>
                ))}
            </nav>

            <div className="mt-auto hidden pt-10 md:block">
                <p className="text-xs text-slate-500">
                    SimPlan v0.2
                </p>
                <p className="mt-1 text-xs text-slate-600">
                    Local development
                </p>
            </div>
        </aside>
    );
}
