
import { useState } from "react";

import Sidebar from "./components/Sidebar";
import Today from "./pages/Today";
import WeeklyPlan from "./pages/WeeklyPlan";
import Courses from "./pages/Courses";
import Settings from "./pages/Settings";

import {
    mockDailyPlan,
    mockWeeklyPlan,
    mockAssessments,
    mockPreferences,
} from "./data/mockData";

import type {
    DailyPlan,
    Page,
    Assessment,
    StudyPreferences,
} from "./types/planner";

function App() {
    const [activePage, setActivePage] =
        useState<Page>("Today");

    const [plan, setPlan] =
        useState<DailyPlan>(mockDailyPlan);

    const [assessments, setAssessments] =
        useState<Assessment[]>(mockAssessments);

    const [preferences, setPreferences] =
        useState<StudyPreferences>(mockPreferences);

    const [planStale, setPlanStale] = useState(false);

    function handleLogStudy(id: string, minutes: number) {
        if (!Number.isInteger(minutes) || minutes <= 0) {
            return;
        }

        setPlan((previous) => ({
            ...previous,
            targets: previous.targets.map((target) =>
                target.id === id
                    ? {
                        ...target,
                        studiedMinutes:
                            target.studiedMinutes + minutes,
                    }
                    : target
            ),
        }));

        setPlanStale(true);
    }

    function handleAddAssessment(assessment: Assessment) {
        setAssessments((previous) => [
            ...previous,
            assessment,
        ]);

        setPlanStale(true);
    }

    function handleUpdateAssessment(assessment: Assessment) {
        setAssessments((previous) =>
            previous.map((item) =>
                item.id === assessment.id
                    ? assessment
                    : item
            )
        );

        setPlanStale(true);
    }

    function handleDeleteAssessment(id: string) {
        setAssessments((previous) =>
            previous.filter((item) => item.id !== id)
        );

        setPlanStale(true);
    }

    function handleSavePreferences(value: StudyPreferences) {
        setPreferences(value);
        setPlanStale(true);
    }

    return (
        <div className="min-h-screen bg-slate-950 text-slate-100">
            <div className="flex min-h-screen flex-col md:flex-row">
                <Sidebar
                    activePage={activePage}
                    onNavigate={setActivePage}
                />

                <main className="min-w-0 flex-1 p-4 sm:p-6 lg:p-8">

                    <div className="mx-auto mb-5 max-w-7xl rounded-lg border border-slate-800 px-4 py-3 text-xs text-slate-400">
                        Development mode — mock planning data.
                        Changes are not saved permanently.
                    </div>

                    {planStale &&
                        (activePage === "Today" ||
                         activePage === "Weekly Plan") && (
                            <div className="mx-auto mb-5 max-w-7xl rounded-lg border border-amber-500/20 bg-amber-500/5 px-4 py-3 text-sm text-amber-300">
                                Academic state has changed.
                                Recommendations have not been
                                recalculated because the optimization
                                backend is not connected yet.
                            </div>
                        )}

                    {activePage === "Today" && (
                        <Today
                            plan={plan}
                            onLogStudy={handleLogStudy}
                        />
                    )}

                    {activePage === "Weekly Plan" && (
                        <WeeklyPlan
                            days={mockWeeklyPlan}
                            assessments={mockAssessments}
                        />
                    )}

                    {activePage === "Courses" && (
                        <Courses
                            assessments={assessments}
                            onAdd={handleAddAssessment}
                            onUpdate={handleUpdateAssessment}
                            onDelete={handleDeleteAssessment}
                        />
                    )}

                    {activePage === "Settings" && (
                        <Settings
                            preferences={preferences}
                            onSave={handleSavePreferences}
                        />
                    )}
                </main>
            </div>
        </div>
    );
}

export default App;
