import { Link } from "react-router-dom";
import { Calendar, Building2, CheckCircle2, XCircle } from "lucide-react";

const STATUS_LABELS = {
  not_applied: { label: "Not Applied", color: "bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-300" },
  applied: { label: "Applied", color: "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300" },
  interview_scheduled: {
    label: "Interview Scheduled",
    color: "bg-amber-100 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300",
  },
  selected: { label: "Selected", color: "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300" },
  rejected: { label: "Rejected", color: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300" },
};

export default function JobCard({ job }) {
  const status = STATUS_LABELS[job.application_status] || STATUS_LABELS.not_applied;
  const deadline = job.deadline ? new Date(job.deadline) : null;
  const daysLeft = deadline ? Math.ceil((deadline - new Date()) / (1000 * 60 * 60 * 24)) : null;

  return (
    <Link
      to={`/jobs/${job.id}`}
      className="block bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-5 hover:shadow-md hover:border-brand-300 dark:hover:border-brand-700 transition-all"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="font-semibold text-base">{job.role}</h3>
          <p className="text-sm text-gray-500 dark:text-gray-400 flex items-center gap-1 mt-0.5">
            <Building2 size={14} /> {job.company_name}
          </p>
        </div>
        <span className={`text-xs font-medium px-2.5 py-1 rounded-full whitespace-nowrap ${status.color}`}>
          {status.label}
        </span>
      </div>

      {job.description && (
        <p className="text-sm text-gray-600 dark:text-gray-400 mt-3 line-clamp-2">
          {job.description}
        </p>
      )}

      <div className="flex items-center justify-between mt-4 pt-3 border-t border-gray-100 dark:border-gray-800">
        <div className="flex items-center gap-1.5 text-sm text-gray-500 dark:text-gray-400">
          <Calendar size={14} />
          {deadline ? (
            <span className={daysLeft <= 1 ? "text-red-500 font-medium" : ""}>
              {daysLeft >= 0 ? `${daysLeft} day(s) left` : "Closed"}
            </span>
          ) : (
            "No deadline listed"
          )}
        </div>

        {job.eligibility_check && (
          <div className="flex items-center gap-1.5 text-sm">
            {job.eligibility_check.eligible ? (
              <span className="flex items-center gap-1 text-green-600 dark:text-green-400">
                <CheckCircle2 size={14} /> Eligible
              </span>
            ) : (
              <span className="flex items-center gap-1 text-gray-400">
                <XCircle size={14} /> Not Eligible
              </span>
            )}
          </div>
        )}
      </div>
    </Link>
  );
}
