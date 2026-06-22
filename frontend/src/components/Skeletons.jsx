export function StatCardSkeleton() {
  return (
    <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-5 flex items-center gap-4">
      <div className="skeleton h-12 w-12 rounded-lg" />
      <div className="space-y-2 flex-1">
        <div className="skeleton h-3 w-20" />
        <div className="skeleton h-6 w-12" />
      </div>
    </div>
  );
}

export function JobCardSkeleton() {
  return (
    <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-5 space-y-3">
      <div className="flex justify-between">
        <div className="skeleton h-5 w-40" />
        <div className="skeleton h-5 w-16" />
      </div>
      <div className="skeleton h-4 w-28" />
      <div className="skeleton h-4 w-full" />
      <div className="skeleton h-4 w-3/4" />
    </div>
  );
}

export function TableRowSkeleton({ columns = 4 }) {
  return (
    <tr>
      {Array.from({ length: columns }).map((_, i) => (
        <td key={i} className="py-3 px-4">
          <div className="skeleton h-4 w-full" />
        </td>
      ))}
    </tr>
  );
}
