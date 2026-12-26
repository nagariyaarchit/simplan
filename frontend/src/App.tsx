import { useState } from "react";

import Sidebar from "./components/Sidebar";
import Today from "./pages/Today";

import { mockDailyPlan } from "./data/mockData";

import type { DailyPlan, Page } from "./types/planner";

function App() {
    const [activePage, setActivePage] =
        useState<Page>("Today");

    const [plan, setPlan] =
        useState<DailyPlan>(mockDailyPlan);

    function handleLogStudy(
        id: string,
        minutes: number
    ) {
        if (
            !Number.isInteger(minutes) ||
            minutes <= 0
        ) {
            return;
        }

        setPlan((previousPlan) => ({
            ...previousPlan,

            targets: previousPlan.targets.map((target) =>
                target.id === id
                    ? {
                          ...target,
                          studiedMinutes:
                              target.studiedMinutes + minutes,
                      }
                    : target
            ),
        }));
    }

    return (
        <div className="min-h-screen bg-slate-950 text-slate-100">

            <div className="flex min-h-screen flex-col md:flex-row">

                <Sidebar
                    activePage={activePage}
                    onNavigate={setActivePage}
                />

                <main className="min-w-0 flex-1 p-4 sm:p-6 lg:p-8">

                    {activePage === "Today" ? (
                        <Today
                            plan={plan}
                            onLogStudy={handleLogStudy}
                        />
                    ) : (
                        <div className="mx-auto max-w-7xl">

                            <h2 className="text-3xl font-semibold">
                                {activePage}
                            </h2>

                            <div className="mt-6 rounded-xl border border-dashed border-slate-700 p-10 text-center">

                                <p className="text-slate-400">
                                    This page is under development.
                                </p>

                                <button
                                    onClick={() =>
                                        setActivePage("Today")
                                    }
                                    className="mt-4 cursor-pointer text-sm text-indigo-400 hover:text-indigo-300"
                                >
                                    Return to dashboard
                                </button>
                            </div>
                        </div>
                    )}
                </main>
            </div>
        </div>
    );
}

export default App;
