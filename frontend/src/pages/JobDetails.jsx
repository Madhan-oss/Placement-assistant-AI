import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import toast from "react-hot-toast";
import { ArrowLeft, Sparkles, ExternalLink, CheckCircle2, XCircle } from "lucide-react";
import Layout from "../components/Layout";
import api from "../services/api";

const STATUS_OPTIONS = [
  { value: "not_applied", label: "Not Applied" },
  { value: "applied", label: "Applied" },
  { value: "interview_scheduled", label: "Interview Scheduled" },
  { value: "selected", label: "Selected" },
  { value: "rejected", label: "Rejected" },
];

export default function JobDetails() {
  const { id } = useParams();
  const [job, setJob] = useState(null);
  const [loading, setLoading] = useState(true);
  const [summarizing, setSummarizing] = useState(false);
  const [aiSummary, setAiSummary] = useState(null);
  const [updatingStatus, setUpdatingStatus] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const res = await api.get(`/jobs/${id}`);
        setJob(res.data.job);
        if (res.data.job.ai_summary) {
          setAiSummary({
            summary: res.data.job.ai_summary,
            skills: res.data.job.ai_skills ? res.data.job.ai_skills.split(",") : [],
            rounds: res.data.job.ai_rounds ? res.data.job.ai_rounds.split(",") : [],
          });
        }
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id]);

  const handleSummarize = async () => {
    setSummarizing(true);
    try {
      const res = await api.post(`/ai/jobs/${id}/summarize`);
      setAiSummary(res.data);
    } catch (err) {
      toast.error(err.response?.data?.error || "Could not generate AI summary");
    } finally {
      setSummarizing(false);
    }
  };

  const handleStatusChange = async (status) => {
    setUpdatingStatus(true);
    try {
      await api.post(`/applications/${id}`, { application_status: status });
      setJob((j) => ({ ...j, application_status: status }));
      toast.success("Application status updated");
    } catch (err) {
      toast.error(err.response?.data?.error || "Could not update status");
    } finally {
      setUpdatingStatus(false);
    }
  };

  if (loading) {
    return (
      <Layout title="Job Details">
        <div className="space-y-4">
          <div className="skeleton h-8 w-64" />
          <div className="skeleton h-40 w-full" />
        </div>
      </Layout>
    );
  }

  if (!job) {
    return (
      <Layout title="Job Details">
        <p>Job not found.</p>
      </Layout>
    );
  }

  return (
    <Layout title="Job Details">
      <Link to="/jobs" className="inline-flex items-center gap-1.5 text-sm text-gray-500 mb-4 hover:text-brand-600">
        <ArrowLeft size={16} /> Back to listings
      </Link>

      <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-6 mb-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold">{job.role}</h2>
            <p className="text-gray-500 dark:text-gray-400">{job.company_name}</p>
          </div>
          {job.eligibility_check && (
            <span
              className={`flex items-center gap-1.5 text-sm font-medium px-3 py-1.5 rounded-full ${
                job.eligibility_check.eligible
                  ? "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300"
                  : "bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-300"
              }`}
            >
              {job.eligibility_check.eligible ? <CheckCircle2 size={16} /> : <XCircle size={16} />}
              {job.eligibility_check.eligible ? "Eligible" : "Not Eligible"}
            </span>
          )}
        </div>

        {job.eligibility_check && !job.eligibility_check.eligible && job.eligibility_check.reasons.length > 0 && (
          <ul className="mt-3 text-sm text-amber-700 dark:text-amber-400 list-disc pl-5 space-y-0.5">
            {job.eligibility_check.reasons.map((r, i) => (
              <li key={i}>{r}</li>
            ))}
          </ul>
        )}

        <div className="grid sm:grid-cols-2 gap-4 mt-5 text-sm">
          <div>
            <p className="text-gray-500 dark:text-gray-400">Deadline</p>
            <p className="font-medium">
              {job.deadline ? new Date(job.deadline).toLocaleString() : "N/A"}
            </p>
          </div>
          <div>
            <p className="text-gray-500 dark:text-gray-400">Eligibility Criteria</p>
            <p className="font-medium">{job.eligibility || "Not specified"}</p>
          </div>
        </div>

        {job.apply_link && (
          <a
            href={job.apply_link}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 mt-5 bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium px-4 py-2.5 rounded-lg"
          >
            Apply Now <ExternalLink size={14} />
          </a>
        )}

        <div className="mt-6">
          <label className="text-sm text-gray-500 dark:text-gray-400 block mb-1.5">
            Your Application Status
          </label>
          <select
            value={job.application_status}
            disabled={updatingStatus}
            onChange={(e) => handleStatusChange(e.target.value)}
            className="rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent px-3 py-2 text-sm"
          >
            {STATUS_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-6 mb-5">
        <h3 className="font-semibold mb-2">Job Description</h3>
        <p className="text-sm text-gray-600 dark:text-gray-400 whitespace-pre-line">
          {job.description || "No description available."}
        </p>
      </div>

      <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-6">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-semibold flex items-center gap-2">
            <Sparkles size={18} className="text-brand-500" /> AI Job Summary
          </h3>
          <button
            onClick={handleSummarize}
            disabled={summarizing}
            className="text-sm font-medium text-brand-600 dark:text-brand-400 disabled:opacity-50"
          >
            {summarizing ? "Generating…" : aiSummary ? "Regenerate" : "Generate"}
          </button>
        </div>

        {aiSummary ? (
          <div className="space-y-3 text-sm">
            <div>
              <p className="text-gray-500 dark:text-gray-400 mb-1">Summary</p>
              <p>{aiSummary.summary}</p>
            </div>
            {aiSummary.skills?.length > 0 && (
              <div>
                <p className="text-gray-500 dark:text-gray-400 mb-1">Required Skills</p>
                <div className="flex flex-wrap gap-1.5">
                  {aiSummary.skills.map((s, i) => (
                    <span key={i} className="bg-brand-50 dark:bg-brand-900/30 text-brand-700 dark:text-brand-300 px-2 py-0.5 rounded-md text-xs">
                      {s.trim()}
                    </span>
                  ))}
                </div>
              </div>
            )}
            {aiSummary.rounds?.length > 0 && (
              <div>
                <p className="text-gray-500 dark:text-gray-400 mb-1">Selection Process</p>
                <p>{aiSummary.rounds.join(" → ")}</p>
              </div>
            )}
          </div>
        ) : (
          <p className="text-sm text-gray-400">No AI summary yet. Click Generate to create one.</p>
        )}
      </div>
    </Layout>
  );
}
