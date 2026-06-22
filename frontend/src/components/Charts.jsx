import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import { Bar, Line, Pie } from "react-chartjs-2";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

const baseOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
};

export function ApplicationsPerMonthChart({ data }) {
  const chartData = {
    labels: data.map((d) => d.month),
    datasets: [
      {
        label: "Applications",
        data: data.map((d) => d.count),
        borderColor: "#3366ff",
        backgroundColor: "rgba(51,102,255,0.15)",
        tension: 0.3,
        fill: true,
      },
    ],
  };
  return (
    <div className="h-64">
      <Line data={chartData} options={baseOptions} />
    </div>
  );
}

export function JobsByCompanyChart({ data }) {
  const chartData = {
    labels: data.map((d) => d.company),
    datasets: [
      {
        label: "Jobs",
        data: data.map((d) => d.count),
        backgroundColor: "#3366ff",
        borderRadius: 6,
      },
    ],
  };
  return (
    <div className="h-64">
      <Bar data={chartData} options={baseOptions} />
    </div>
  );
}

export function JobsByStatusChart({ data }) {
  const colors = { open: "#22c55e", closed: "#9ca3af", expired: "#ef4444" };
  const chartData = {
    labels: data.map((d) => d.status),
    datasets: [
      {
        data: data.map((d) => d.count),
        backgroundColor: data.map((d) => colors[d.status] || "#3366ff"),
      },
    ],
  };
  return (
    <div className="h-64">
      <Pie data={chartData} options={{ ...baseOptions, plugins: { legend: { display: true, position: "bottom" } } }} />
    </div>
  );
}
