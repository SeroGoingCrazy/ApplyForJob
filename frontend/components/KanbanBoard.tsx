"use client";

import { DragDropContext, type DropResult } from "@hello-pangea/dnd";
import type { Application, ReorderItem } from "@/lib/types";
import { STATUS_OPTIONS } from "@/lib/constants";
import KanbanColumn from "./KanbanColumn";

interface KanbanBoardProps {
  applications: Application[];
  onReorder: (updates: ReorderItem[]) => void;
  onNotesUpdate: (jobId: string, notes: string) => void;
  onOptimisticUpdate: (apps: Application[]) => void;
}

function groupByStatus(apps: Application[]): Record<string, Application[]> {
  const groups: Record<string, Application[]> = {};
  for (const s of STATUS_OPTIONS) {
    groups[s] = [];
  }
  for (const app of apps) {
    const key = groups[app.status] ? app.status : "applied";
    groups[key].push(app);
  }
  for (const key of Object.keys(groups)) {
    groups[key].sort((a, b) => a.board_order - b.board_order);
  }
  return groups;
}

export default function KanbanBoard({
  applications,
  onReorder,
  onNotesUpdate,
  onOptimisticUpdate,
}: KanbanBoardProps) {
  const grouped = groupByStatus(applications);

  const handleDragEnd = (result: DropResult) => {
    const { source, destination } = result;
    if (!destination) return;
    if (
      source.droppableId === destination.droppableId &&
      source.index === destination.index
    )
      return;

    const sourceStatus = source.droppableId;
    const destStatus = destination.droppableId;
    const sourceItems = [...grouped[sourceStatus]];
    const [moved] = sourceItems.splice(source.index, 1);

    if (sourceStatus === destStatus) {
      // Reorder within the same column
      sourceItems.splice(destination.index, 0, moved);
      const updates: ReorderItem[] = sourceItems.map((app, i) => ({
        job_id: app.job_id,
        status: sourceStatus,
        board_order: i,
      }));

      // Optimistic update
      const newApps = applications.map((app) => {
        const update = updates.find((u) => u.job_id === app.job_id);
        return update ? { ...app, board_order: update.board_order } : app;
      });
      onOptimisticUpdate(newApps);
      onReorder(updates);
    } else {
      // Move to different column
      const destItems = [...grouped[destStatus]];
      const movedApp = { ...moved, status: destStatus };
      destItems.splice(destination.index, 0, movedApp);

      const updates: ReorderItem[] = [
        ...sourceItems.map((app, i) => ({
          job_id: app.job_id,
          status: sourceStatus,
          board_order: i,
        })),
        ...destItems.map((app, i) => ({
          job_id: app.job_id,
          status: destStatus,
          board_order: i,
        })),
      ];

      // Optimistic update
      const newApps = applications.map((app) => {
        const update = updates.find((u) => u.job_id === app.job_id);
        if (!update) return app;
        return { ...app, status: update.status, board_order: update.board_order };
      });
      onOptimisticUpdate(newApps);
      onReorder(updates);
    }
  };

  return (
    <DragDropContext onDragEnd={handleDragEnd}>
      <div className="flex gap-4 overflow-x-auto pb-4">
        {STATUS_OPTIONS.map((status) => (
          <KanbanColumn
            key={status}
            status={status}
            applications={grouped[status]}
            onNotesUpdate={onNotesUpdate}
          />
        ))}
      </div>
    </DragDropContext>
  );
}
