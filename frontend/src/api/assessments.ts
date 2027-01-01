
import { apiRequest } from "./client";

import type {
  Assessment,
} from "../types/planner";


export interface CreateAssessmentRequest {
  course: string;
  title: string;
  deadline: string;
  estimatedMinutes: number;
  color?: string;
}


export interface UpdateAssessmentRequest {
  remainingMinutes?: number;
  deadline?: string;
  completed?: boolean;
}


export const assessmentApi = {

  list(): Promise<Assessment[]> {

    return apiRequest<Assessment[]>(
      "/assessments",
    );
  },

  create(
    assessment: CreateAssessmentRequest,
  ): Promise<Assessment> {

    return apiRequest<Assessment>(
      "/assessments",
      {
        method: "POST",
        body: JSON.stringify(assessment),
      },
    );
  },

  update(
    id: string,
    changes: UpdateAssessmentRequest,
  ): Promise<Assessment> {

    return apiRequest<Assessment>(
      `/assessments/${encodeURIComponent(id)}`,
      {
        method: "PATCH",
        body: JSON.stringify(changes),
      },
    );
  },

  remove(id: string): Promise<void> {

    return apiRequest<void>(
      `/assessments/${encodeURIComponent(id)}`,
      {
        method: "DELETE",
      },
    );
  },
};
