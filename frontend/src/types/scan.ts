export type Severity = "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";

export interface Finding {
  id: string;
  tool: string;
  severity: Severity;
  title: string;
  description: string;
  file_path: string;
  line_number?: number;
  recommendation: string;
}

export interface Scan {
  id: number;
  repo_url: string;
  repo_name: string;
  security_score: number;
  total_findings: number;
  critical_count: number;
  high_count: number;
  medium_count: number;
  low_count: number;
  created_at: string;
  findings: Finding[];
}

export type ScanSummary = Omit<Scan, "findings">;
