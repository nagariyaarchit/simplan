
import { apiRequest } from "./client";

import type {
  Assessment,
} from "../types/planner";


export interface StudyLog {
  id: string;
  assessmentId: string;
  studyDate: string;
  minutes: number;
  createdAt: string;
}


export interface StudyLogResult {
  log: StudyLog;
  assessment: Assessment;
}


export const studyLogApi = {

  create(
    assessmentId: string,
    minutes: number,
    studyDate?: string,
  ): Promise<StudyLogResult> {

    return apiRequest<StudyLogResult>(
      "/study-logs",
      {
        method: "POST",
        body: JSON.stringify({
          assessmentId,
          minutes,
          studyDate,
        }),
      },
    );
  },

  list(
    assessmentId?: string,
    studyDate?: string,
  ): Promise<StudyLog[]> {

    const params = new URLSearchParams();

    if (assessmentId) {
      params.set("assessment_id", assessmentId);
    }

    if (studyDate) {
      params.set("study_date", studyDate);
    }

    const query = params.toString();

    return apiRequest<StudyLog[]>(
      `/study-logs${query ? `?${query}` : ""}`,
    );
  },
};
