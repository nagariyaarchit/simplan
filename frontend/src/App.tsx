

import { useEffect, useState } from "react";

import Sidebar from "./components/Sidebar";
import Today from "./pages/Today";
import WeeklyPlan from "./pages/WeeklyPlan";
import Courses from "./pages/Courses";
import Settings from "./pages/Settings";

import { assessmentApi } from "./api/assessments";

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

    const [preferences, setPreferences] =
        useState<StudyPreferences>(mockPreferences);

    const [assessments, setAssessments] =
        useState<Assessment[]>([]);

    const [loadingAssessments, setLoadingAssessments] =
        useState(true);

    const [apiError, setApiError] =
        useState<string | null>(null);

    const [savingAssessment, setSavingAssessment] =
        useState(false);

    const [planStale, setPlanStale] =
        useState(false);


    // Load real assessments from the backend.

    useEffect(() => {

        let cancelled = false;

        async function loadAssessments() {

            try {

                const data = await assessmentApi.list();

                if (!cancelled) {
                    setAssessments(data);
                    setApiError(null);
                }

            } catch (error) {

                if (!cancelled) {
                    setApiError(
                        error instanceof Error
                            ? error.message
                            : "Failed to load assessments"
                    );
                }

            } finally {

                if (!cancelled) {
                    setLoadingAssessments(false);
                }
            }
        }

        void loadAssessments();

        return () => {
            cancelled = true;
        };

    }, []);


    // Today page remains mocked for now.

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
    }


    // Create a real assessment.

    async function handleAddAssessment(
        assessment: Assessment
    ) {

        setSavingAssessment(true);
        setApiError(null);

        try {

            const created = await assessmentApi.create({
                course: assessment.course,
                title: assessment.title,
                deadline: assessment.deadline,
                estimatedMinutes: assessment.estimatedMinutes,
                color: assessment.color,
            });

            setAssessments((previous) => [
                ...previous,
                created,
            ]);

            setPlanStale(true);

        } catch (error) {

            setApiError(
                error instanceof Error
                    ? error.message
                    : "Failed to create assessment"
            );

            throw error;

        } finally {

            setSavingAssessment(false);
        }
    }


    // Update a real assessment.

    async function handleUpdateAssessment(
        assessment: Assessment
    ) {

        setSavingAssessment(true);
        setApiError(null);

        try {

            const updated = await assessmentApi.update(
                assessment.id,
                {
                    remainingMinutes:
                        assessment.remainingMinutes,
                    deadline: assessment.deadline,
                    completed:
                        assessment.remainingMinutes === 0,
                }
            );

            setAssessments((previous) =>
                previous.map((item) =>
                    item.id === updated.id
                        ? updated
                        : item
                )
            );

            setPlanStale(true);

        } catch (error) {

            setApiError(
                error instanceof Error
                    ? error.message
                    : "Failed to update assessment"
            );

            throw error;

        } finally {

            setSavingAssessment(false);
        }
    }


    // Archive a real assessment.

    async function handleDeleteAssessment(id: string) {

        setSavingAssessment(true);
        setApiError(null);

        try {

            await assessmentApi.remove(id);

            setAssessments((previous) =>
                previous.filter((item) => item.id !== id)
            );

            setPlanStale(true);

        } catch (error) {

            setApiError(
                error instanceof Error
                    ? error.message
                    : "Failed to archive assessment"
            );

            throw error;

        } finally {

            setSavingAssessment(false);
        }
    }


    // Preferences remain mocked for now.

    function handleSavePreferences(
        value: StudyPreferences
    ) {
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
                        Development mode — Courses uses the real
                        database. Planning and settings remain mocked.
                    </div>

                    {apiError && (
                        <div
                            role="alert"
                            className="mb-4 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300"
                        >
                            {apiError}
                        </div>
                    )}

                    {planStale &&
                        (activePage === "Today" ||
                         activePage === "Weekly Plan") && (

                            <div className="mx-auto mb-5 max-w-7xl rounded-lg border border-amber-500/20 bg-amber-500/5 px-4 py-3 text-sm text-amber-300">
                                Academic state has changed.
                                The planning backend is not connected yet.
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
                        loadingAssessments ? (
                            <div className="p-6 text-slate-400">
                                Loading assessments...
                            </div>
                        ) : (
                            <Courses
                                assessments={assessments}
                                onAdd={handleAddAssessment}
                                onUpdate={handleUpdateAssessment}
                                onDelete={handleDeleteAssessment}
                                saving={savingAssessment}
                            />
                        )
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
