import { notFound } from "next/navigation";
import { Workspace } from "@/features/workspace/Workspace";
export default async function Page({
  params,
}: {
  params: Promise<{ opportunityId: string; view: string }>;
}) {
  const { opportunityId, view } = await params;
  if (!["bid-pack", "scope-review", "clarifications", "answers"].includes(view))
    notFound();
  return <Workspace id={opportunityId} view={view} />;
}
