import { CustomerDetailPage } from "@/features/customers/customer-detail-page";

export default function CustomerDetailRoute({ params }: { params: { customerId: string } }) {
  return <CustomerDetailPage customerId={params.customerId} />;
}
