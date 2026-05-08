export interface ResumeItem {
  title: string;
  organization: string;
  date_range: string;
  details: string[];
}

export interface ResumeSection {
  section_name: string;
  items: ResumeItem[];
  raw_items: string[];
}

export interface Resume {
  name: string;
  email: string;
  phone: string;
  linkedin: string;
  website: string;
  language: string;
  summary: string;
  sections: ResumeSection[];
}

export interface Application {
  job_id: string;
  job_title: string;
  company: string;
  url: string;
  applied_at: string;
  method: string;
  status: string;
  resume_path: string;
  cover_letter_path: string;
  notes: string;
  board_order: number;
  updated_at: string;
}

export interface ReorderItem {
  job_id: string;
  status: string;
  board_order: number;
}

export interface Job {
  job_id: string;
  title: string;
  company: string;
  location: string;
  url: string;
  platform: string;
  salary_range: string;
  job_type: string;
  is_remote: boolean;
  date_posted: string;
  description: string;
}

export interface JobSearchParams {
  search_term: string;
  location?: string;
  site_name?: string[];
  results_wanted?: number;
  job_type?: string;
  is_remote?: boolean;
  hours_old?: number;
  country_indeed?: string;
}

export interface JobSearchResponse {
  total: number;
  jobs: Job[];
}

export interface ScrapedJd {
  title: string;
  company: string;
  description: string;
}

export interface SuggestionRewrite {
  section: string;
  before: string;
  after: string;
}

export interface Suggestions {
  strengths: string[];
  gaps: string[];
  keywords: string[];
  rewrites: SuggestionRewrite[];
  ats_tips: string[];
}

export interface ApplicationStats {
  total: number;
  applied?: number;
  interview?: number;
  rejected?: number;
  offer?: number;
  [key: string]: number | undefined;
}
