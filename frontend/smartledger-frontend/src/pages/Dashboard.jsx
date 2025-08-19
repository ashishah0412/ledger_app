import React, { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { analyticsAPI, customerAPI, paymentAPI } from '../lib/api';
import { formatCurrency, formatDate } from '../lib/utils';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Alert, AlertDescription } from '../components/ui/alert';
import { 
  DollarSign, 
  Users, 
  TrendingUp, 
  AlertTriangle,
  ArrowUpRight,
  ArrowDownRight
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const Dashboard = () => {
  const [timeRange, setTimeRange] = useState('12');

  // Fetch analytics data
  const { data: analytics, isLoading: analyticsLoading, error: analyticsError } = useQuery({
    queryKey: ['analytics'],
    queryFn: () => analyticsAPI.getComplete(),
  });

  // Fetch recent customers
  const { data: customers, isLoading: customersLoading } = useQuery({
    queryKey: ['customers', { limit: 5 }],
    queryFn: () => customerAPI.getAll({ limit: 5 }),
  });

  // Fetch overdue payments
  const { data: overduePayments, isLoading: paymentsLoading } = useQuery({
    queryKey: ['payments', { overdue_only: true, limit: 5 }],
    queryFn: () => paymentAPI.getAll({ overdue_only: true, limit: 5 }),
  });

  if (analyticsLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (analyticsError) {
    return (
      <Alert variant="destructive">
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>
          Failed to load dashboard data. Please try again.
        </AlertDescription>
      </Alert>
    );
  }

  const summary = analytics?.data?.summary || {};
  const monthlyData = analytics?.data?.monthly_analytics || [];
  const topCustomers = analytics?.data?.top_customers || [];
  const overdueAccounts = analytics?.data?.overdue_accounts || [];

  // Prepare chart data
  const chartData = monthlyData.map(item => ({
    month: `${item.month.substring(0, 3)} ${item.year}`,
    credits: parseFloat(item.total_credits || 0),
    debits: parseFloat(item.total_debits || 0),
    net: parseFloat(item.net_flow || 0),
  }));

  const pieData = [
    { name: 'Receivables', value: parseFloat(summary.total_receivables || 0), color: '#10b981' },
    { name: 'Payables', value: parseFloat(summary.total_payables || 0), color: '#f59e0b' },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Overview of your business finances</p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Receivables</CardTitle>
            <ArrowUpRight className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {formatCurrency(summary.total_receivables || 0)}
            </div>
            <p className="text-xs text-muted-foreground">Money owed to you</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Payables</CardTitle>
            <ArrowDownRight className="h-4 w-4 text-red-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">
              {formatCurrency(summary.total_payables || 0)}
            </div>
            <p className="text-xs text-muted-foreground">Money you owe</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Net Balance</CardTitle>
            <TrendingUp className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className={`text-2xl font-bold ${
              (summary.net_balance || 0) >= 0 ? 'text-green-600' : 'text-red-600'
            }`}>
              {formatCurrency(summary.net_balance || 0)}
            </div>
            <p className="text-xs text-muted-foreground">Overall position</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Customers</CardTitle>
            <Users className="h-4 w-4 text-purple-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{summary.total_customers || 0}</div>
            <p className="text-xs text-muted-foreground">Active customers</p>
          </CardContent>
        </Card>
      </div>

      {/* Overdue Alert */}
      {summary.overdue_amount > 0 && (
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            You have {formatCurrency(summary.overdue_amount)} in overdue payments from {summary.overdue_customers} customers.
          </AlertDescription>
        </Alert>
      )}

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Monthly Cash Flow */}
        <Card>
          <CardHeader>
            <CardTitle>Monthly Cash Flow</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip formatter={(value) => formatCurrency(value)} />
                <Bar dataKey="credits" fill="#10b981" name="Credits" />
                <Bar dataKey="debits" fill="#ef4444" name="Debits" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Balance Distribution */}
        <Card>
          <CardHeader>
            <CardTitle>Balance Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  dataKey="value"
                  label={({ name, value }) => `${name}: ${formatCurrency(value)}`}
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => formatCurrency(value)} />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top Customers */}
        <Card>
          <CardHeader>
            <CardTitle>Top Customers</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {topCustomers.length > 0 ? (
                topCustomers.map((customer) => (
                  <div key={customer.customer_id} className="flex items-center justify-between">
                    <div>
                      <p className="font-medium">{customer.customer_name}</p>
                      <p className="text-sm text-gray-500">
                        {customer.transaction_count} transactions
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="font-medium">{formatCurrency(customer.total_amount)}</p>
                    </div>
                  </div>
                ))
              ) : (
                <p className="text-gray-500 text-center py-4">No customer data available</p>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Overdue Accounts */}
        <Card>
          <CardHeader>
            <CardTitle>Overdue Accounts</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {overdueAccounts.length > 0 ? (
                overdueAccounts.slice(0, 5).map((account) => (
                  <div key={account.customer_id} className="flex items-center justify-between">
                    <div>
                      <p className="font-medium">{account.customer_name}</p>
                      <p className="text-sm text-red-500">
                        {account.days_overdue} days overdue
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="font-medium text-red-600">
                        {formatCurrency(account.overdue_amount)}
                      </p>
                    </div>
                  </div>
                ))
              ) : (
                <p className="text-gray-500 text-center py-4">No overdue accounts</p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;

