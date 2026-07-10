import { VendorDetailPage } from "@/features/vendors/vendor-detail-page";

export default function VendorDetailRoute({ params }: { params: { vendorId: string } }) {
  return <VendorDetailPage vendorId={params.vendorId} />;
}
