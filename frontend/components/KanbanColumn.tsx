"use client";

import { Droppable } from "@hello-pangea/dnd";
import type { Application } from "@/lib/types";
import { STATUS_COLORS } from "@/lib/constants";
import KanbanCard from "./KanbanCard";

interface KanbanColumnProps {
  status: string;
  applications: Application[];
  onNotesUpdate: (jobId: string, notes: string) => void;
}

export default function KanbanColumn({
  status,
  applications,
  onNotesUpdate,
}: KanbanColumnProps) {
  const colorClass = STATUS_COLORS[status] ?? "bg-gray-50 text-gray-700 ring-gray-500/20";
  const label = status.charAt(0).toUpperCase() + status.slice(1);

  return (
    <div className="flex flex-col min-w-[280px] w-[280px] bg-gray-50 rounded-xl border border-gray-200">
      <div className="flex items-center justify-between px-3 py-2.5 border-b border-gray-200">
        <span
          className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset ${colorClass}`}
        >
          {label}
        </span>
        <span className="text-xs text-gray-400 font-medium">
          {applications.length}
        </span>
      </div>

      <Droppable droppableId={status}>
        {(provided, snapshot) => (
          <div
            ref={provided.innerRef}
            {...provided.droppableProps}
            className={`flex-1 p-2 overflow-y-auto min-h-[200px] transition-colors ${
              snapshot.isDraggingOver ? "bg-blue-50/50" : ""
            }`}
          >
            {applications.length === 0 ? (
              <div className="flex items-center justify-center h-full">
                <p className="text-xs text-gray-300">No applications</p>
              </div>
            ) : (
              applications.map((app, index) => (
                <KanbanCard
                  key={app.job_id}
                  application={app}
                  index={index}
                  onNotesUpdate={onNotesUpdate}
                />
              ))
            )}
            {provided.placeholder}
          </div>
        )}
      </Droppable>
    </div>
  );
}
