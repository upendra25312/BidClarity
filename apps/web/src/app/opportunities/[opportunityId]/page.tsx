import { Workspace } from "@/features/workspace/Workspace";
export default async function Page({
  params,
}: {
  params: Promise<{ opportunityId: string }>;
}) {
  const { opportunityId } = await params;
  return <Workspace id={opportunityId} view="overview" />;
}
