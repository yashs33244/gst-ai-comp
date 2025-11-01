"use client"

import { useState, useEffect } from "react"
import { useSearchParams } from "next/navigation"
import { gstApi } from "@/lib/gst-api"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { RefreshCw, Download, CheckCircle, AlertTriangle, XCircle } from "lucide-react"
import { useToast } from "@/hooks/use-toast"

export default function ReconciliationPage() {
  const { toast } = useToast()
  const searchParams = useSearchParams()
  const orgId = searchParams.get("org")
  
  const [returnPeriod, setReturnPeriod] = useState("")
  const [loading, setLoading] = useState(false)
  const [summary, setSummary] = useState<any>(null)

  const handleRunReconciliation = async () => {
    if (!orgId || !returnPeriod) {
      toast({
        title: "Error",
        description: "Please select a return period",
        variant: "destructive",
      })
      return
    }
    
    try {
      setLoading(true)
      await gstApi.runReconciliation(orgId, returnPeriod)
      toast({
        title: "Success",
        description: "Reconciliation started successfully",
      })
      
      // Load summary
      const summaryData = await gstApi.getReconciliationSummary(orgId, returnPeriod)
      setSummary(summaryData)
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.message || "Failed to run reconciliation",
        variant: "destructive",
      })
    } finally {
      setLoading(false)
    }
  }

  const handleSyncGSTR2A = async () => {
    if (!orgId || !returnPeriod) return
    
    try {
      setLoading(true)
      await gstApi.syncGSTR2A(orgId, returnPeriod)
      toast({
        title: "Success",
        description: "GSTR-2A data synced successfully",
      })
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.message || "Failed to sync GSTR-2A",
        variant: "destructive",
      })
    } finally {
      setLoading(false)
    }
  }

  if (!orgId) {
    return (
      <Card>
        <CardContent className="py-12 text-center">
          <p className="text-[var(--label-secondary)]">Please select an organization first</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-[34px] font-bold">Reconciliation</h1>
        <p className="mt-2 text-[17px] text-[var(--label-secondary)]">
          Match your invoices with GSTR-2A/2B data
        </p>
      </div>

      {/* Configuration Card */}
      <Card>
        <CardHeader>
          <CardTitle>Run Reconciliation</CardTitle>
          <CardDescription>
            Select the return period and sync with GSTN
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="return_period">Return Period</Label>
              <Input
                id="return_period"
                type="month"
                value={returnPeriod}
                onChange={(e) => setReturnPeriod(e.target.value)}
                placeholder="YYYY-MM"
              />
            </div>
            <div className="flex items-end gap-2">
              <Button 
                onClick={handleSyncGSTR2A} 
                disabled={loading || !returnPeriod}
                variant="outline"
                className="flex-1"
              >
                <Download className="mr-2 h-4 w-4" />
                Sync GSTR-2A
              </Button>
              <Button 
                onClick={handleRunReconciliation} 
                disabled={loading || !returnPeriod}
                className="flex-1 bg-[var(--ios-blue)] text-white"
              >
                <RefreshCw className={`mr-2 h-4 w-4 ${loading ? "animate-spin" : ""}`} />
                {loading ? "Running..." : "Run Reconciliation"}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Summary Results */}
      {summary && (
        <>
          <div className="grid gap-4 md:grid-cols-3">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-[13px] font-medium text-[var(--label-secondary)]">
                  Matched
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-3">
                  <CheckCircle className="h-8 w-8 text-[var(--ios-green)]" />
                  <div>
                    <p className="text-[28px] font-bold">{summary.matched_count || 0}</p>
                    <p className="text-[13px] text-[var(--label-secondary)]">Invoices matched</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-[13px] font-medium text-[var(--label-secondary)]">
                  Mismatched
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-3">
                  <AlertTriangle className="h-8 w-8 text-[var(--ios-orange)]" />
                  <div>
                    <p className="text-[28px] font-bold">{summary.mismatched_count || 0}</p>
                    <p className="text-[13px] text-[var(--label-secondary)]">Need attention</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-[13px] font-medium text-[var(--label-secondary)]">
                  Not Found
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-3">
                  <XCircle className="h-8 w-8 text-[var(--ios-red)]" />
                  <div>
                    <p className="text-[28px] font-bold">{summary.not_found_count || 0}</p>
                    <p className="text-[13px] text-[var(--label-secondary)]">Missing in GSTR</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Match Rate</CardTitle>
              <CardDescription>Overall reconciliation accuracy</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[15px]">Match Rate</span>
                  <span className="text-[20px] font-bold">{summary.match_rate || 0}%</span>
                </div>
                <div className="h-4 bg-[var(--fill-tertiary)] rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-[var(--ios-green)]" 
                    style={{ width: `${summary.match_rate || 0}%` }}
                  />
                </div>
              </div>
            </CardContent>
          </Card>

          {summary.top_mismatches && summary.top_mismatches.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Top Mismatches</CardTitle>
                <CardDescription>Invoices requiring manual review</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {summary.top_mismatches.map((mismatch: any, idx: number) => (
                    <div key={idx} className="flex items-center justify-between p-3 rounded-lg bg-[var(--fill-tertiary)]">
                      <div>
                        <p className="font-medium">{mismatch.match_status}</p>
                        <p className="text-[13px] text-[var(--label-secondary)]">
                          Risk Score: {mismatch.risk_score}
                        </p>
                      </div>
                      <div className="text-right">
                        <p className="font-mono text-[15px] text-[var(--ios-red)]">
                          ₹{mismatch.itc_at_risk?.toLocaleString()}
                        </p>
                        <p className="text-[13px] text-[var(--label-secondary)]">ITC at Risk</p>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </>
      )}
    </div>
  )
}

