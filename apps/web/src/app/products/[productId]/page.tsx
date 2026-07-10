import { ProductDetailPage } from "@/features/products/product-detail-page";

export default function ProductDetailRoute({ params }: { params: { productId: string } }) {
  return <ProductDetailPage productId={params.productId} />;
}
