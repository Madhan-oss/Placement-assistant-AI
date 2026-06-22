import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Briefcase, CheckCircle2, ClipboardCheck, AlarmClock } from "lucide-react";
import Layout from "../components/Layout";
import StatCard from "../components/StatCard";
import { StatCardSkeleton, TableRowSkeleton } from "../components/Skeletons";
import {
  ApplicationsPerMonthChart,
  JobsByCompanyChart,
  JobsByStatusChart,
} from "../components/Charts";
import api from "../services/api";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [appsPerMonth, setAppsPerMonth] = useState([]);
  const [jobsByCompany, setJobsByCompany] = useState([]);
  const [jobsByStatus, setJobsByStatus] = useState([]);
  const [recentJobs, setRecentJobs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [statsRes, monthRes, companyRes, statusRes, recentRes] = await Promise.all([
          api.get("/dashboard/stats"),
          api.get("/dashboard/charts/applications-per-month"),
          api.get("/dashboard/charts/jobs-by-company"),
          api.get("/dashboard/charts/jobs-by-status"),
          api.get("/dashboard/recent-jobs"),
        ]);
        if (!active) return;
        setStats(statsRes.data);
        setAppsPerMonth(monthRes.data.data);
        setJobsByCompany(companyRes.data.data);
        setJobsByStatus(statusRes.data.data);
        setRecentJobs(recentRes.data.jobs);
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  return (
    <Layout title="Dashboard">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {loading || !stats ? (
          Array.from({ length: 4 }).map((_, i) => <StatCardSkeleton key={i} />)
        ) : (
          <>
            <StatCard label="Total Jobs" value={stats.total_jobs} icon={Briefcase} accent="brand" />
            <StatCard label="Eligible Jobs" value={stats.eligible_jobs} icon={CheckCircle2} accent="green" />
            <StatCard label="Applied Jobs" value={stats.applied_jobs} icon={ClipboardCheck} accent="amber" />
            <StatCard label="Upcoming Deadlines" value={stats.upcoming_deadlines} icon={AlarmClock} accent="rose" />
          </>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-6">
        <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-5 lg:col-span-2">
          <h3 className="font-semibold mb-3">Applications per Month</h3>
          {loading ? <div className="skeleton h-64 w-full" /> : <ApplicationsPerMonthChart data={appsPerMonth} />}
        </div>
        <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-5">
          <h3 className="font-semibold mb-3">Jobs by Status</h3>
          {loading ? <div className="skeleton h-64 w-full" /> : <JobsByStatusChart data={jobsByStatus} />}
        </div>
      </div>

      <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-5 mb-6">
        <h3 className="font-semibold mb-3">Jobs by Company</h3>
        {loading ? <div className="skeleton h-64 w-full" /> : <JobsByCompanyChart data={jobsByCompany} />}
      </div>

      <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl overflow-hidden">
        <div className="flex items-center justify-between p-5 pb-3">
          <h3 className="font-semibold">Recent Jobs</h3>
          <Link to="/jobs" className="text-sm text-brand-600 dark:text-brand-400 font-medium">
            View all
          </Link>
        </div>
        <table className="w-full text-sm">
          <thead className="text-left text-gray-500 dark:text-gray-400 border-y border-gray-100 dark:border-gray-800">
            <tr>
              <th className="py-2 px-5 font-medium">Company</th>
              <th className="py-2 px-4 font-medium">Role</th>
              <th className="py-2 px-4 font-medium">Deadline</th>
              <th className="py-2 px-4 font-medium">Status</th>
            </tr>
          </thead>
          <tbody>
            {loading
              ? Array.from({ length: 5 }).map((_, i) => <TableRowSkeleton key={i} columns={4} />)
              : recentJobs.map((job) => (
                  <tr
                    key={job.id}
                    className="border-b border-gray-50 dark:border-gray-800/50 last:border-0 hover:bg-gray-50 dark:hover:bg-gray-800/40"
                  >
                    <td className="py-3 px-5">
                      <Link to={`/jobs/${job.id}`} className="font-medium hover:text-brand-600">
                        {job.company_name}
                      </Link>
                    </td>
                    <td className="py-3 px-4">{job.role}</td>
                    <td className="py-3 px-4">
                      {job.deadline ? new Date(job.deadline).toLocaleDateString() : "N/A"}
                    </td>
                    <td className="py-3 px-4 capitalize">{job.status}</td>
                  </tr>
                ))}
          </tbody>
        </table>
      </div>
    </Layout>
  );
}
