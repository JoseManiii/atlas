import { RouteDetailPage } from "@/features/shipping/route-detail-page";

export default function ShippingRouteDetailRoute({ params }: { params: { routeId: string } }) {
  return <RouteDetailPage routeId={params.routeId} />;
}
