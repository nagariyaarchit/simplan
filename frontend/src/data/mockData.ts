import type { DailyPlan } from "../types/planner";

export const mockDailyPlan: DailyPlan = {
    date: "2026-12-28",
    capacityMinutes: 360,

    targets: [
        {
            id: "math237-quiz",
            course: "MATH 237",
            assessment: "Quiz preparation",
            deadline: "2026-12-29",
            targetMinutes: 120,
            studiedMinutes: 0,
            color: "#818cf8",
        },
        {
            id: "stat230-quiz",
            course: "STAT 230",
            assessment: "Quiz preparation",
            deadline: "2027-01-01",
            targetMinutes: 90,
            studiedMinutes: 0,
            color: "#60a5fa",
        },
        {
            id: "co250-assignment",
            course: "CO 250",
            assessment: "Assignment",
            deadline: "2027-01-01",
            targetMinutes: 90,
            studiedMinutes: 0,
            color: "#34d399",
        },
    ],

    commitments: [
        {
            id: "lecture-1",
            title: "STAT 230 Lecture",
            start: "09:30",
            end: "10:20",
        },
        {
            id: "lecture-2",
            title: "MATH 237 Lecture",
            start: "11:30",
            end: "12:20",
        },
        {
            id: "gym",
            title: "Gym",
            start: "18:00",
            end: "20:00",
        },
    ],

    suggestedWindows: [
        {
            id: "afternoon",
            label: "Afternoon",
            start: "13:30",
            end: "17:30",
        },
        {
            id: "evening",
            label: "Evening",
            start: "20:45",
            end: "23:00",
        },
    ],
};
