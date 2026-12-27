export interface StudyTarget {
    id: string;
    course: string;
    assessment: string;
    deadline: string;
    targetMinutes: number;
    studiedMinutes: number;
    color: string;
}

export interface Commitment {
    id: string;
    title: string;
    start: string;
    end: string;
}

export interface StudyWindow {
    id: string;
    label: string;
    start: string;
    end: string;
}

export interface DailyPlan {
    date: string;
    capacityMinutes: number;
    targets: StudyTarget[];
    commitments: Commitment[];
    suggestedWindows: StudyWindow[];
}

export interface Assessment {
    id: string;
    course: string;
    title: string;
    deadline: string;
    estimatedMinutes: number;
    remainingMinutes: number;
    color: string;
    completed: boolean;
}

export interface StudyPreferences {
    dailyLimits: number[];
    earliestStart: string;
    latestFinish: string;
    preferredPeriod: "morning" | "afternoon" | "evening" | "none";
    maxContinuousMinutes: number;
    breakMinutes: number;
}

export interface WeeklyAllocation {
    assessmentId: string;
    minutes: number;
}

export interface WeeklyDay {
    date: string;
    capacityMinutes: number;
    allocations: WeeklyAllocation[];
}

export type Page =
    | "Today"
    | "Weekly Plan"
    | "Courses"
    | "Settings";
