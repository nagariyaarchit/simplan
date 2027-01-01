import type {
    DailyPlan,
    Assessment,
    StudyPreferences,
    WeeklyDay,
} from "../types/planner";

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

export const mockAssessments: Assessment[] = [
    {
        id: "math237-quiz",
        course: "MATH 237",
        title: "Quiz preparation",
        deadline: "2026-12-29T10:00",
        estimatedMinutes: 180,
        remainingMinutes: 180,
        color: "#818cf8",
        completed: false,
    },
    {
        id: "stat230-quiz",
        course: "STAT 230",
        title: "Quiz preparation",
        deadline: "2027-01-01T12:00",
        estimatedMinutes: 360,
        remainingMinutes: 360,
        color: "#60a5fa",
        completed: false,
    },
    {
        id: "co250-assignment",
        course: "CO 250",
        title: "Assignment",
        deadline: "2027-01-01T23:59",
        estimatedMinutes: 240,
        remainingMinutes: 240,
        color: "#34d399",
        completed: false,
    },
    {
        id: "cs234-assignment",
        course: "CS 234",
        title: "Assignment",
        deadline: "2027-01-01T23:59",
        estimatedMinutes: 240,
        remainingMinutes: 240,
        color: "#fbbf24",
        completed: false,
    },
];

export const mockPreferences: StudyPreferences = {
    dailyLimits: [360, 240, 240, 240, 240, 300, 300],
    earliestStart: "09:00",
    latestFinish: "23:00",
    preferredPeriod: "evening",
    maxContinuousMinutes: 90,
    breakMinutes: 15,
};

export const mockWeeklyPlan: WeeklyDay[] = [
    {
        date: "2026-12-28",
        capacityMinutes: 360,
        allocations: [
            { assessmentId: "math237-quiz", minutes: 120 },
            { assessmentId: "stat230-quiz", minutes: 90 },
            { assessmentId: "co250-assignment", minutes: 90 },
        ],
    },
    {
        date: "2026-12-29",
        capacityMinutes: 240,
        allocations: [
            { assessmentId: "math237-quiz", minutes: 60 },
            { assessmentId: "stat230-quiz", minutes: 120 },
            { assessmentId: "cs234-assignment", minutes: 60 },
        ],
    },
    {
        date: "2026-12-30",
        capacityMinutes: 240,
        allocations: [
            { assessmentId: "stat230-quiz", minutes: 90 },
            { assessmentId: "co250-assignment", minutes: 90 },
            { assessmentId: "cs234-assignment", minutes: 60 },
        ],
    },
    {
        date: "2026-12-31",
        capacityMinutes: 240,
        allocations: [
            { assessmentId: "stat230-quiz", minutes: 60 },
            { assessmentId: "co250-assignment", minutes: 60 },
            { assessmentId: "cs234-assignment", minutes: 120 },
        ],
    },
    {
        date: "2027-01-01",
        capacityMinutes: 240,
        allocations: [],
    },
    {
        date: "2027-01-02",
        capacityMinutes: 300,
        allocations: [],
    },
    {
        date: "2027-01-03",
        capacityMinutes: 300,
        allocations: [],
    },
];
