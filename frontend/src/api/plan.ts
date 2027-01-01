import { apiRequest } from "./client";
import type { WeeklyDay } from "../types/planner";

export interface PlanResponse {
    status: string;
    days: WeeklyDay[];
    totalRequiredMinutes: number;
    totalAllocatedMinutes: number;
    totalUnallocatedMinutes: number;
    shortfall: Record<string, number>;
    pending: Record<string, number>;
    peakUtilization: number;
}

export const planApi = {
    recalculate(): Promise<PlanResponse> {
        return apiRequest<PlanResponse>("/plan/recalculate", { method: "POST" });
    },
};
