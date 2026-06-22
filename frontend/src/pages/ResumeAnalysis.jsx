import { useState, useEffect } from "react";
import toast from "react-hot-toast";
import { Upload, FileCheck2 } from "lucide-react";
import Layout from "../components/Layout";
import api from "../services/api";

export default function ResumeAnalysis() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [hasResume, setHasResume] = useState(false);
  const [jobs, setJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState("");
  const [matching, setMatching] = useState(false);
  const [result, setResult] = useState(null);

  useEffect(() => {
    api.get("/auth/me").then((res) => setHasResume(!!res.data.user.resume_path));
    api.get("/jobs", { params: { per_page: 50 } }).then((res) => setJobs(res.data.jobs));
  }, []);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("resume", file);
      await api.post("/resume/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setHasResume(true);
      toast.success("Resume uploaded successfully");
    } catch (err) {
      toast.error(err.response?.data?.error || "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleMatch = async () => {
    if (!selectedJobId) return;
    setMatching(true);
    setResult(null);
    try {
      const res = await api.post(`/ai/resume-match/${selectedJobId}`);
      setResult(res.data);
    } catch (err) {
      toast.error(err.response?.data?.error || "Could not compute match score");
    } finally {
      setMatching(false);
    }
  };

  return (
    <Layout title="Resume Analysis">
      <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-6 mb-5">
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <Upload size={18} /> Upload Resume
        </h3>
        <form onSubmit={handleUpload} className="flex flex-col sm:flex-row gap-3">
          <input
            type="file"
            accept=".pdf,.docx"
            onChange={(e) => setFile(e.target.files[0])}
            className="flex-1 text-sm border border-gray-300 dark:border-gray-700 rounded-lg px-3 py-2 bg-transparent"
          />
          <button
            type="submit"
            disabled={!file || uploading}
            className="bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium px-4 py-2 rounded-lg disabled:opacity-50"
          >
            {uploading ? "Uploading…" : "Upload"}
          </button>
        </form>
        {hasResume && (
          <p className="flex items-center gap-1.5 text-sm text-green-600 dark:text-green-400 mt-3">
            <FileCheck2 size={16} /> Resume on file
          </p>
        )}
      </div>

      <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-6">
        <h3 className="font-semibold mb-3">Resume Match Score</h3>
        <div className="flex flex-col sm:flex-row gap-3 mb-4">
          <select
            value={selectedJobId}
            onChange={(e) => setSelectedJobId(e.target.value)}
            className="flex-1 text-sm rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent px-3 py-2"
          >
            <option value="">Select a job…</option>
            {jobs.map((j) => (
              <option key={j.id} value={j.id}>
                {j.company_name} — {j.role}
              </option>
            ))}
          </select>
          <button
            onClick={handleMatch}
            disabled={!selectedJobId || !hasResume || matching}
            className="bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium px-4 py-2 rounded-lg disabled:opacity-50"
          >
            {matching ? "Analyzing…" : "Check Match"}
          </button>
        </div>

        {!hasResume && (
          <p className="text-sm text-amber-600 dark:text-amber-400">Upload a resume first to use this feature.</p>
        )}

        {result && (
          <div className="space-y-4">
            <div>
              <div className="flex items-center justify-between mb-1">
                <span className="text-sm font-medium">Match Score</span>
                <span className="text-sm font-bold">{result.match_score}%</span>
              </div>
              <div className="w-full h-2.5 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-brand-500 rounded-full transition-all"
                  style={{ width: `${result.match_score}%` }}
                />
              </div>
            </div>

            {result.matching_skills?.length > 0 && (
              <div>
                <p className="text-sm text-gray-500 dark:text-gray-400 mb-1.5">Matching Skills</p>
                <div className="flex flex-wrap gap-1.5">
                  {result.matching_skills.map((s, i) => (
                    <span key={i} className="bg-green-50 dark:bg-green-900/30 text-green-700 dark:text-green-300 px-2 py-0.5 rounded-md text-xs">
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {result.missing_skills?.length > 0 && (
              <div>
                <p className="text-sm text-gray-500 dark:text-gray-400 mb-1.5">Missing Skills</p>
                <div className="flex flex-wrap gap-1.5">
                  {result.missing_skills.map((s, i) => (
                    <span key={i} className="bg-red-50 dark:bg-red-900/30 text-red-700 dark:text-red-300 px-2 py-0.5 rounded-md text-xs">
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {result.suggestions?.length > 0 && (
              <div>
                <p className="text-sm text-gray-500 dark:text-gray-400 mb-1.5">Suggestions</p>
                <ul className="text-sm list-disc pl-5 space-y-1">
                  {result.suggestions.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
}
