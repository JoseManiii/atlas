export type CompanyRecord = {
  id: string;
  name: string;
  industry: string;
  currency: string;
  timezone: string;
  status: string;
  users: UserRecord[];
  warehouses: WarehouseRecord[];
  createdAt: string;
  updatedAt: string;
};

export type UserRecord = {
  id: string;
  firstName: string;
  lastName: string;
  email: string;
  role: string;
  status: string;
  createdAt: string;
  updatedAt: string;
};

export type WarehouseRecord = {
  id: string;
  name: string;
  code: string;
  status: string;
  city: string;
  region: string;
  country: string;
  timezone: string;
  createdAt: string;
  updatedAt: string;
};

export const companies: CompanyRecord[] = [
  {
    id: "caribe-wholesale",
    name: "Caribe Wholesale Distribution",
    industry: "Wholesale Distribution",
    currency: "USD",
    timezone: "America/Puerto_Rico",
    status: "Active",
    createdAt: "Jul 3, 2026",
    updatedAt: "Jul 3, 2026",
    users: [
      {
        id: "ana-rivera",
        firstName: "Ana",
        lastName: "Rivera",
        email: "ana@caribewholesale.example",
        role: "Admin",
        status: "Active",
        createdAt: "Jul 3, 2026",
        updatedAt: "Jul 3, 2026",
      },
      {
        id: "marcos-vega",
        firstName: "Marcos",
        lastName: "Vega",
        email: "marcos@caribewholesale.example",
        role: "Warehouse Lead",
        status: "Active",
        createdAt: "Jul 3, 2026",
        updatedAt: "Jul 3, 2026",
      },
      {
        id: "lia-santos",
        firstName: "Lia",
        lastName: "Santos",
        email: "lia@caribewholesale.example",
        role: "Purchasing",
        status: "Invited",
        createdAt: "Jul 3, 2026",
        updatedAt: "Jul 3, 2026",
      },
    ],
    warehouses: [
      {
        id: "bayamon-dc",
        name: "Bayamon Distribution Center",
        code: "BAY",
        status: "Active",
        city: "Bayamon",
        region: "PR",
        country: "PR",
        timezone: "America/Puerto_Rico",
        createdAt: "Jul 3, 2026",
        updatedAt: "Jul 3, 2026",
      },
      {
        id: "ponce-crossdock",
        name: "Ponce Crossdock",
        code: "PON",
        status: "Maintenance",
        city: "Ponce",
        region: "PR",
        country: "PR",
        timezone: "America/Puerto_Rico",
        createdAt: "Jul 3, 2026",
        updatedAt: "Jul 3, 2026",
      },
    ],
  },
  {
    id: "metro-supply",
    name: "Metro Hospitality Supply",
    industry: "Foodservice Distribution",
    currency: "USD",
    timezone: "America/New_York",
    status: "Onboarding",
    createdAt: "Jul 3, 2026",
    updatedAt: "Jul 3, 2026",
    users: [
      {
        id: "nora-chen",
        firstName: "Nora",
        lastName: "Chen",
        email: "nora@metro.example",
        role: "Admin",
        status: "Active",
        createdAt: "Jul 3, 2026",
        updatedAt: "Jul 3, 2026",
      },
    ],
    warehouses: [
      {
        id: "orlando-dc",
        name: "Orlando Distribution Center",
        code: "ORL",
        status: "Active",
        city: "Orlando",
        region: "FL",
        country: "US",
        timezone: "America/New_York",
        createdAt: "Jul 3, 2026",
        updatedAt: "Jul 3, 2026",
      },
    ],
  },
];

export function getCompany(companyId: string) {
  return companies.find((company) => company.id === companyId);
}
