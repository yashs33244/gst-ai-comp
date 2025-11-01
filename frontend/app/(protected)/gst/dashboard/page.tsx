"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Skeleton } from "@/components/ui/skeleton";
import { gstApi, type Organization, type DashboardSummary } from "@/lib/gst-api";
import { 
  FileText, 
  TrendingUp, 
  AlertCircle, 
  CheckCircle2, 
  XCircle, 
  Calendar,
  Upload,
  RefreshCcw
} from "lucide-react";

export default function GSTDashboard() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [selectedOrg, setSelectedOrg] = useState<Organization | null>(null);
  const [summary, setSummary] = useState<DashboardSummary | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (selectedOrg) {
      loadDashboardSummary();
    }
  }, [selectedOrg]);

  const loadData = async () => {
    try {
      setLoading(true);
      const orgs = await gstApi.getOrganizations();
      setOrganizations(orgs);
      
      if (orgs.length > 0) {
        setSelectedOrg(orgs[0]);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load organizations");
    } finally {
      setLoading(false);
    }
  };

  const loadDashboardSummary = async () => {
    if (!selectedOrg) return;
    
    try {
      const data = await gstApi.getDashboardSummary(selectedOrg.id);
      setSummary(data);
    } catch (err: any) {
      console.error("Failed to load dashboard summary:", err);
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      maximumFractionDigits: 0,
    }).format(amount);
  };

  if (loading) {
    return (
      <div className="container mx-auto py-8 space-y-6">
        <Skeleton className="h-12 w-64" />
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <Skeleton key={i} className="h-32" />
          ))}
        </div>
      </div>
    );
  }

  if (organizations.length === 0) {
    return (
      <div className="container mx-auto py-8">
        <Card>
          <CardHeader>
            <CardTitle>Welcome to GST Compliance</CardTitle>
            <CardDescription>
              Get started by creating your organization
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button onClick={() => router.push("/gst/organizations")}>
              Create Organization
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="container mx-auto py-8 space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold">GST Compliance Dashboard</h1>
          <p className="text-muted-foreground">
            {selectedOrg?.business_name} ({selectedOrg?.gstin})
          </p>
        </div>
        <div className="flex gap-2">
          <Button onClick={() => router.push(`/gst/invoices?org=${selectedOrg?.id}`)}>
            <Upload className="mr-2 h-4 w-4" />
            Upload Invoice
          </Button>
          <Button variant="outline" onClick={loadDashboardSummary}>
            <RefreshCcw className="mr-2 h-4 w-4" />
            Refresh
          </Button>
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Key Metrics */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total ITC Available</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {summary ? formatCurrency(summary.total_itc_available) : "₹0"}
            </div>
            <p className="text-xs text-muted-foreground">From matched invoices</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Potential ITC Lost</CardTitle>
            <AlertCircle className="h-4 w-4 text-destructive" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-destructive">
              {summary ? formatCurrency(summary.potential_itc_lost) : "₹0"}
            </div>
            <p className="text-xs text-muted-foreground">From unmatched invoices</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Match Rate</CardTitle>
            <CheckCircle2 className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {summary ? `${summary.match_rate.toFixed(1)}%` : "0%"}
            </div>
            <p className="text-xs text-muted-foreground">
              {summary?.reconciled_invoices || 0} of {summary?.total_invoices || 0} invoices
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Upcoming Deadlines</CardTitle>
            <Calendar className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {summary?.upcoming_deadlines_count || 0}
            </div>
            <p className="text-xs text-muted-foreground">
              {summary?.overdue_deadlines_count || 0} overdue
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>Common tasks and operations</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-4 md:grid-cols-3">
          <Button
            variant="outline"
            className="h-24 flex flex-col gap-2"
            onClick={() => router.push(`/gst/invoices?org=${selectedOrg?.id}`)}
          >
            <FileText className="h-6 w-6" />
            <span>Manage Invoices</span>
          </Button>
          <Button
            variant="outline"
            className="h-24 flex flex-col gap-2"
            onClick={() => router.push(`/gst/reconciliation?org=${selectedOrg?.id}`)}
          >
            <RefreshCcw className="h-6 w-6" />
            <span>Reconciliation</span>
          </Button>
          <Button
            variant="outline"
            className="h-24 flex flex-col gap-2"
            onClick={() => router.push(`/gst/gstr3b?org=${selectedOrg?.id}`)}
          >
            <FileText className="h-6 w-6" />
            <span>GSTR-3B</span>
          </Button>
        </CardContent>
      </Card>

      {/* Top Mismatches */}
      {summary && summary.top_mismatches && summary.top_mismatches.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Top Mismatches</CardTitle>
            <CardDescription>Invoices requiring attention</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {summary.top_mismatches.map((mismatch) => (
                <div
                  key={mismatch.id}
                  className="flex items-center justify-between p-4 border rounded-lg"
                >
                  <div className="flex items-center gap-4">
                    <XCircle className="h-5 w-5 text-destructive" />
                    <div>
                      <p className="font-medium">{mismatch.match_status}</p>
                      <p className="text-sm text-muted-foreground">
                        Risk Score: {mismatch.risk_score}
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="font-medium">
                      {formatCurrency(mismatch.itc_at_risk)}
                    </p>
                    <p className="text-sm text-muted-foreground">ITC at Risk</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

