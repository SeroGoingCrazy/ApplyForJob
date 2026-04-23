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
}

export interface ApplicationStats {
  total: number;
  applied?: number;
  interview?: number;
  rejected?: number;
  offer?: number;
  [key: string]: number | undefined;
}
