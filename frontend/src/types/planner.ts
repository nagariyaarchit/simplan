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

export type Page =
    | "Today"
    | "Weekly Plan"
    | "Courses"
    | "Settings";
