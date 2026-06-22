import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import Layout from "../components/Layout";
import api from "../services/api";

const STATUS_COLUMNS = [
  { value: "not_applied", label: "Not Applied" },
  { value: "applied", label: "Applied" },
  { value: "interview_scheduled", label: "Interview Scheduled" },
  { value: "selected", label: "Selected" },
  { value: "rejected", label: "Rejected" },
];

export default function ApplicationTracker() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.get("/applications");
      setApplications(res.data.applications);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleStatusChange = async (jobId, status) => {
    try {
      await api.post(`/applications/${jobId}`, { application_status: status });
      toast.success("Status updated");
      load();
    } catch (err) {
      toast.error(err.response?.data?.error || "Could not update status");
    }
  };

  return (
    <Layout title="Application Tracker">
      {loading ? (
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
          {STATUS_COLUMNS.map((col) => (
            <div key={col.value} className="skeleton h-48 rounded-xl" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
          {STATUS_COLUMNS.map((col) => {
            const items = applications.filter((a) => a.application_status === col.value);
            return (
              <div key={col.value} className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-4">
                <h3 className="font-semibold text-sm mb-3 flex items-center justify-between">
                  {col.label}
                  <span className="text-xs bg-gray-100 dark:bg-gray-800 px-2 py-0.5 rounded-full">
                    {items.length}
                  </span>
                </h3>
                <div className="space-y-2">
                  {items.map((app) => (
                    <div
                      key={app.id}
                      className="border border-gray-100 dark:border-gray-800 rounded-lg p-3 text-sm"
                    >
                      <Link to={`/jobs/${app.job_id}`} className="font-medium hover:text-brand-600 block">
                        {app.job?.company_name}
                      </Link>
                      <p className="text-gray-500 dark:text-gray-400 text-xs mb-2">{app.job?.role}</p>
                      <select
                        value={app.application_status}
                        onChange={(e) => handleStatusChange(app.job_id, e.target.value)}
                        className="w-full text-xs rounded-md border border-gray-300 dark:border-gray-700 bg-transparent px-2 py-1"
                      >
                        {STATUS_COLUMNS.map((opt) => (
                          <option key={opt.value} value={opt.value}>
                            {opt.label}
                          </option>
                        ))}
                      </select>
                    </div>
                  ))}
                  {items.length === 0 && (
                    <p className="text-xs text-gray-400 text-center py-4">No applications</p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </Layout>
  );
}
