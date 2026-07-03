import { notFound } from "next/navigation";

import { CompanyDetailPage } from "@/features/company-domain/company-management";
import { getCompany } from "@/features/company-domain/company-data";

type CompanyPageProps = {
  params: {
    companyId: string;
  };
};

export default function CompanyPage({ params }: CompanyPageProps) {
  const company = getCompany(params.companyId);

  if (!company) {
    notFound();
  }

  return <CompanyDetailPage company={company} />;
}
