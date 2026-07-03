import { notFound } from "next/navigation";

import { ActionWorkspace } from "@/features/actions/action-workspace";
import { getActionItem } from "@/features/actions/action-data";

type ActionPageProps = {
  params: {
    actionId: string;
  };
};

export default function ActionPage({ params }: ActionPageProps) {
  const action = getActionItem(params.actionId);

  if (!action) {
    notFound();
  }

  return <ActionWorkspace action={action} />;
}
