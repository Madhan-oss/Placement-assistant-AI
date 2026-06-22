import { useEffect, useState, useCallback } from "react";
import { Search, SlidersHorizontal } from "lucide-react";
import Layout from "../components/Layout";
import JobCard from "../components/JobCard";
import { JobCardSkeleton } from "../components/Skeletons";
import api from "../services/api";

export default function JobListings() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [eligibleOnly, setEligibleOnly] = useState(false);
  const [appliedFilter, setAppliedFilter] = useState(""); // "", "true", "false"
  const [sort, setSort] = useState("posted_desc");
  const [showFilters, setShowFilters] = useState(false);

  const fetchJobs = useCallback(async () => {
    setLoading(true);
    try {
      const params = { search: search || undefined, sort };
      if (eligibleOnly) params.eligible_only = "true";
      if (appliedFilter) params.applied = appliedFilter;

      const res = await api.get("/jobs", { params });
      setJobs(res.data.jobs);
    } finally {
      setLoading(false);
    }
  }, [search, eligibleOnly, appliedFilter, sort]);

  useEffect(() => {
    const timeout = setTimeout(fetchJobs, 300); // debounce search typing
    return () => clearTimeout(timeout);
  }, [fetchJobs]);

  return (
    <Layout title="Job Listings">
      <div className="flex flex-col sm:flex-row gap-3 mb-4">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by company, role, or keyword…"
            className="w-full pl-10 pr-3 py-2.5 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-900 focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
        </div>
        <button
          onClick={() => setShowFilters((s) => !s)}
          className="flex items-center gap-2 px-4 py-2.5 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-900 text-sm font-medium"
        >
          <SlidersHorizontal size={16} /> Filters
        </button>
      </div>

      {showFilters && (
        <div className="flex flex-wrap gap-3 mb-5 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-4">
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={eligibleOnly}
              onChange={(e) => setEligibleOnly(e.target.checked)}
              className="rounded"
            />
            Eligible only
          </label>

          <select
            value={appliedFilter}
            onChange={(e) => setAppliedFilter(e.target.value)}
            className="text-sm rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent px-2 py-1"
          >
            <option value="">All applications</option>
            <option value="true">Applied</option>
            <option value="false">Not applied</option>
          </select>

          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="text-sm rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent px-2 py-1"
          >
            <option value="posted_desc">Newest first</option>
            <option value="deadline_asc">Deadline (soonest)</option>
            <option value="deadline_desc">Deadline (latest)</option>
          </select>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {loading
          ? Array.from({ length: 6 }).map((_, i) => <JobCardSkeleton key={i} />)
          : jobs.map((job) => <JobCard key={job.id} job={job} />)}
      </div>

      {!loading && jobs.length === 0 && (
        <div className="text-center text-gray-500 dark:text-gray-400 py-16">
          No jobs match your filters.
        </div>
      )}
    </Layout>
  );
}
