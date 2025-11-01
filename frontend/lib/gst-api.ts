/**
 * GST API client
 */

import api from "./api";


export interface Organization {
  id: string;
  gstin: string;
  business_name: string;
  state_code: string;
  created_at: string;
}

export interface Invoice {
  id: string;
  seller_gstin: string;
  seller_name?: string;
  invoice_no: string;
  invoice_date: string;
  taxable_value: number;
  cgst_amount?: number;
  sgst_amount?: number;
  igst_amount?: number;
  total_value: number;
  status: string;
  is_reconciled: boolean;
  ocr_confidence?: number;
}

export interface DashboardSummary {
  total_itc_available: number;
  potential_itc_lost: number;
  total_invoices: number;
  reconciled_invoices: number;
  unreconciled_invoices: number;
  match_rate: number;
  upcoming_deadlines_count: number;
  overdue_deadlines_count: number;
  top_mismatches: Array<{
    id: string;
    match_status: string;
    risk_score: number;
    itc_at_risk: number;
  }>;
}

export const gstApi = {
  // Organizations
  async createOrganization(data: {
    gstin: string;
    business_name: string;
    state_code: string;
  }): Promise<Organization> {
    const response = await api.post("/api/gst/organizations", data);
    return response.data;
  },

  async getOrganizations(): Promise<Organization[]> {
    const response = await api.get("/api/gst/organizations");
    return response.data;
  },

  // Invoices
  async uploadInvoice(organizationId: string, file: File) {
    const formData = new FormData();
    formData.append("file", file);

    const response = await api.post(`/api/gst/invoices/upload?organization_id=${organizationId}`, formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data;
  },

  async bulkImportInvoices(organizationId: string, file: File) {
    const formData = new FormData();
    formData.append("file", file);

    const response = await api.post(
      `/api/gst/invoices/bulk-import?organization_id=${organizationId}`,
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    );
    return response.data;
  },

  async getInvoices(params: {
    organization_id: string;
    page?: number;
    page_size?: number;
    status?: string;
    is_reconciled?: boolean;
  }) {
    const queryParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined) {
        queryParams.append(key, String(value));
      }
    });

    const response = await api.get(`/api/gst/invoices?${queryParams.toString()}`);
    return response.data;
  },

  async getInvoice(invoiceId: string, organizationId: string): Promise<Invoice> {
    const response = await api.get(`/api/gst/invoices/${invoiceId}?organization_id=${organizationId}`);
    return response.data;
  },

  async updateInvoice(invoiceId: string, organizationId: string, data: Partial<Invoice>) {
    const response = await api.patch(`/api/gst/invoices/${invoiceId}?organization_id=${organizationId}`, data);
    return response.data;
  },

  async deleteInvoice(invoiceId: string, organizationId: string) {
    const response = await api.delete(`/api/gst/invoices/${invoiceId}?organization_id=${organizationId}`);
    return response.data;
  },

  async downloadTemplate() {
    const response = await fetch("/api/gst/invoices/template/csv", {
      headers: {
        Authorization: `Bearer ${localStorage.getItem("access_token")}`,
      },
    });
    return response.blob();
  },

  // Reconciliation
  async runReconciliation(organizationId: string, returnPeriod: string) {
    const response = await api.post("/api/gst/reconciliation/run", {
      organization_id: organizationId,
      return_period: returnPeriod,
    });
    return response.data;
  },

  async getReconciliationSummary(organizationId: string, returnPeriod: string) {
    const response = await api.get(
      `/api/gst/reconciliation/summary?organization_id=${organizationId}&return_period=${returnPeriod}`
    );
    return response.data;
  },

  // GSTR-3B
  async generateGSTR3B(data: {
    organization_id: string;
    return_period: string;
    financial_year: string;
  }) {
    const response = await api.post("/api/gst/gstr3b/generate", data);
    return response.data;
  },

  // Dashboard
  async getDashboardSummary(organizationId: string): Promise<DashboardSummary> {
    const response = await api.get(`/api/gst/dashboard/summary?organization_id=${organizationId}`);
    return response.data;
  },

  // GSTN Sync
  async syncGSTR2A(organizationId: string, returnPeriod: string) {
    const response = await api.post(
      `/api/gst/gstn/sync-2a?organization_id=${organizationId}&return_period=${returnPeriod}`
    );
    return response.data;
  },
};

