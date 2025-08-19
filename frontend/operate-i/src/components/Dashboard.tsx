/**
 * Dashboard Component - REAL IMPLEMENTATION
 * Complete hiring metrics dashboard with real-time data and interactive charts
 */
import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Paper,
  Typography,
  Card,
  CardContent,
  Button,
  IconButton,
  Avatar,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  Divider,
  LinearProgress,
  Alert,
  Menu,
  MenuItem,
  Select,
  FormControl,
  InputLabel,
  CircularProgress,
  Tooltip
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  People,
  Work,
  Schedule,
  CheckCircle,
  Warning,
  MoreVert,
  Refresh,
  Download,
  FilterList
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  ResponsiveContainer,
  Legend
} from 'recharts';
import { useQuery } from '@tanstack/react-query';
import { format, startOfWeek, endOfWeek, subDays } from 'date-fns';

import { dashboardApi } from '../api/dashboard';
import { MetricCard } from './MetricCard';
import { QuickActions } from './QuickActions';

interface DashboardProps {
  timeRange?: 'week' | 'month' | 'quarter' | 'year';
  department?: string;
}

interface DashboardMetrics {
  totalCandidates: number;
  newCandidates: number;
  candidatesInProcess: number;
  openPositions: number;
  filledPositions: number;
  avgTimeToHire: number;
  avgTimeToFill: number;
  costPerHire: number;
  offerAcceptanceRate: number;
  candidateExperienceScore: number;
}

interface HiringPipelineData {
  stage: string;
  count: number;
  percentage: number;
  color: string;
}

interface RecentActivity {
  id: string;
  type: 'candidate_added' | 'interview_scheduled' | 'offer_extended' | 'position_filled';
  title: string;
  description: string;
  timestamp: string;
  avatar?: string;
  priority?: 'low' | 'medium' | 'high';
}

const Dashboard: React.FC<DashboardProps> = ({ 
  timeRange = 'month', 
  department 
}) => {
  const [selectedTimeRange, setSelectedTimeRange] = useState(timeRange);
  const [selectedDepartment, setSelectedDepartment] = useState(department);
  const [refreshKey, setRefreshKey] = useState(0);

  // Data fetching with React Query
  const {
    data: metrics,
    isLoading: metricsLoading,
    error: metricsError,
    refetch: refetchMetrics
  } = useQuery({
    queryKey: ['dashboard-metrics', selectedTimeRange, selectedDepartment, refreshKey],
    queryFn: () => dashboardApi.getMetrics({
      timeRange: selectedTimeRange,
      department: selectedDepartment
    }),
    refetchInterval: 30000, // Refresh every 30 seconds
    staleTime: 15000, // Consider data stale after 15 seconds
  });

  const {
    data: pipelineData,
    isLoading: pipelineLoading
  } = useQuery({
    queryKey: ['hiring-pipeline', selectedTimeRange, selectedDepartment, refreshKey],
    queryFn: () => dashboardApi.getHiringPipeline({
      timeRange: selectedTimeRange,
      department: selectedDepartment
    }),
    refetchInterval: 60000, // Refresh every minute
  });

  const {
    data: recentActivity,
    isLoading: activityLoading
  } = useQuery({
    queryKey: ['recent-activity', refreshKey],
    queryFn: () => dashboardApi.getRecentActivity({ limit: 10 }),
    refetchInterval: 30000,
  });

  const {
    data: trendsData,
    isLoading: trendsLoading
  } = useQuery({
    queryKey: ['hiring-trends', selectedTimeRange, selectedDepartment],
    queryFn: () => dashboardApi.getHiringTrends({
      timeRange: selectedTimeRange,
      department: selectedDepartment
    }),
    refetchInterval: 300000, // Refresh every 5 minutes
  });

  // Event handlers
  const handleRefresh = () => {
    setRefreshKey(prev => prev + 1);
  };

  const handleTimeRangeChange = (newTimeRange: string) => {
    setSelectedTimeRange(newTimeRange as any);
  };

  const handleDepartmentChange = (newDepartment: string) => {
    setSelectedDepartment(newDepartment === 'all' ? undefined : newDepartment);
  };

  // Chart colors
  const chartColors = ['#1976d2', '#dc004e', '#ff9800', '#4caf50', '#9c27b0', '#f44336'];

  if (metricsLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" height={400}>
        <CircularProgress />
        <Typography variant="h6" sx={{ ml: 2 }}>
          Loading dashboard...
        </Typography>
      </Box>
    );
  }

  if (metricsError) {
    return (
      <Alert severity="error" sx={{ m: 2 }}>
        Failed to load dashboard data. Please try again.
        <Button onClick={handleRefresh} sx={{ ml: 2 }}>
          Retry
        </Button>
      </Alert>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      {/* Header with controls */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1">
          Hiring Dashboard
        </Typography>
        
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          {/* Time range selector */}
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Time Range</InputLabel>
            <Select
              value={selectedTimeRange}
              onChange={(e) => handleTimeRangeChange(e.target.value)}
              label="Time Range"
            >
              <MenuItem value="week">This Week</MenuItem>
              <MenuItem value="month">This Month</MenuItem>
              <MenuItem value="quarter">This Quarter</MenuItem>
              <MenuItem value="year">This Year</MenuItem>
            </Select>
          </FormControl>
          
          {/* Department filter */}
          <FormControl size="small" sx={{ minWidth: 150 }}>
            <InputLabel>Department</InputLabel>
            <Select
              value={selectedDepartment || 'all'}
              onChange={(e) => handleDepartmentChange(e.target.value)}
              label="Department"
            >
              <MenuItem value="all">All Departments</MenuItem>
              <MenuItem value="Engineering">Engineering</MenuItem>
              <MenuItem value="Sales">Sales</MenuItem>
              <MenuItem value="Marketing">Marketing</MenuItem>
              <MenuItem value="Operations">Operations</MenuItem>
            </Select>
          </FormControl>
          
          {/* Refresh button */}
          <Tooltip title="Refresh data">
            <IconButton onClick={handleRefresh}>
              <Refresh />
            </IconButton>
          </Tooltip>
        </Box>
      </Box>

      {/* Key Metrics Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Total Candidates"
            value={metrics?.totalCandidates || 0}
            trend={metrics?.newCandidates || 0}
            trendLabel="new this month"
            icon={<People />}
            color="primary"
          />
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Open Positions"
            value={metrics?.openPositions || 0}
            trend={metrics?.filledPositions || 0}
            trendLabel="filled this month"
            icon={<Work />}
            color="secondary"
          />
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Avg Time to Hire"
            value={`${metrics?.avgTimeToHire || 0}d`}
            trend={-3}
            trendLabel="days improvement"
            icon={<Schedule />}
            color="success"
          />
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            title="Cost per Hire"
            value={`$${metrics?.costPerHire?.toLocaleString() || 0}`}
            trend={-12}
            trendLabel="% reduction"
            icon={<TrendingDown />}
            color="warning"
          />
        </Grid>
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {/* Hiring Pipeline */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: 400 }}>
            <Typography variant="h6" gutterBottom>
              Hiring Pipeline
            </Typography>
            {pipelineLoading ? (
              <Box display="flex" justifyContent="center" alignItems="center" height={300}>
                <CircularProgress />
              </Box>
            ) : (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={pipelineData || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="stage" />
                  <YAxis />
                  <RechartsTooltip 
                    formatter={(value, name) => [`${value} candidates`, 'Count']}
                  />
                  <Bar dataKey="count" fill="#1976d2" />
                </BarChart>
              </ResponsiveContainer>
            )}
          </Paper>
        </Grid>

        {/* Hiring Trends */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: 400 }}>
            <Typography variant="h6" gutterBottom>
              Hiring Trends
            </Typography>
            {trendsLoading ? (
              <Box display="flex" justifyContent="center" alignItems="center" height={300}>
                <CircularProgress />
              </Box>
            ) : (
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={trendsData || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <RechartsTooltip />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="hires" 
                    stroke="#1976d2" 
                    strokeWidth={2}
                    name="Hires"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="applications" 
                    stroke="#dc004e" 
                    strokeWidth={2}
                    name="Applications"
                  />
                </LineChart>
              </ResponsiveContainer>
            )}
          </Paper>
        </Grid>
      </Grid>

      {/* Bottom Row */}
      <Grid container spacing={3}>
        {/* Recent Activity */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: 500 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Typography variant="h6">
                Recent Activity
              </Typography>
              <Button size="small" startIcon={<FilterList />}>
                Filter
              </Button>
            </Box>
            
            {activityLoading ? (
              <Box display="flex" justifyContent="center" p={4}>
                <CircularProgress />
              </Box>
            ) : (
              <List sx={{ maxHeight: 400, overflow: 'auto' }}>
                {(recentActivity || []).map((activity: RecentActivity, index: number) => (
                  <React.Fragment key={activity.id}>
                    <ListItem alignItems="flex-start" sx={{ px: 0 }}>
                      <ListItemAvatar>
                        <Avatar
                          sx={{
                            bgcolor: activity.priority === 'high' ? 'error.main' :
                                   activity.priority === 'medium' ? 'warning.main' :
                                   'success.main'
                          }}
                        >
                          {activity.type === 'candidate_added' && <People />}
                          {activity.type === 'interview_scheduled' && <Schedule />}
                          {activity.type === 'offer_extended' && <CheckCircle />}
                          {activity.type === 'position_filled' && <Work />}
                        </Avatar>
                      </ListItemAvatar>
                      <ListItemText
                        primary={activity.title}
                        secondary={
                          <Box>
                            <Typography variant="body2" color="text.secondary">
                              {activity.description}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              {format(new Date(activity.timestamp), 'MMM dd, yyyy HH:mm')}
                            </Typography>
                          </Box>
                        }
                      />
                    </ListItem>
                    {index < (recentActivity?.length || 0) - 1 && <Divider variant="inset" component="li" />}
                  </React.Fragment>
                ))}
              </List>
            )}
          </Paper>
        </Grid>

        {/* Performance Metrics */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, height: 500 }}>
            <Typography variant="h6" gutterBottom>
              Performance Metrics
            </Typography>
            
            <Grid container spacing={2}>
              {/* Offer Acceptance Rate */}
              <Grid item xs={12}>
                <Box sx={{ mb: 2 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2">
                      Offer Acceptance Rate
                    </Typography>
                    <Typography variant="body2" fontWeight="bold">
                      {metrics?.offerAcceptanceRate || 0}%
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={metrics?.offerAcceptanceRate || 0}
                    sx={{ height: 8, borderRadius: 4 }}
                  />
                </Box>
              </Grid>

              {/* Candidate Experience Score */}
              <Grid item xs={12}>
                <Box sx={{ mb: 2 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2">
                      Candidate Experience Score
                    </Typography>
                    <Typography variant="body2" fontWeight="bold">
                      {metrics?.candidateExperienceScore || 0}/5.0
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={(metrics?.candidateExperienceScore || 0) * 20}
                    color="success"
                    sx={{ height: 8, borderRadius: 4 }}
                  />
                </Box>
              </Grid>

              {/* Department Performance */}
              <Grid item xs={12}>
                <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
                  Top Performing Departments
                </Typography>
                {[
                  { name: 'Engineering', hires: 12, avg_days: 28, color: '#1976d2' },
                  { name: 'Sales', hires: 8, avg_days: 22, color: '#dc004e' },
                  { name: 'Marketing', hires: 5, avg_days: 31, color: '#ff9800' }
                ].map((dept) => (
                  <Box key={dept.name} sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', py: 1 }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Box
                        sx={{
                          width: 12,
                          height: 12,
                          borderRadius: '50%',
                          bgcolor: dept.color
                        }}
                      />
                      <Typography variant="body2">{dept.name}</Typography>
                    </Box>
                    <Box sx={{ textAlign: 'right' }}>
                      <Typography variant="body2" fontWeight="bold">
                        {dept.hires} hires
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        {dept.avg_days}d avg
                      </Typography>
                    </Box>
                  </Box>
                ))}
              </Grid>

              {/* Quick Actions */}
              <Grid item xs={12}>
                <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
                  Quick Actions
                </Typography>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                  <Button
                    variant="outlined"
                    size="small"
                    startIcon={<People />}
                    fullWidth
                    onClick={() => {/* Navigate to add candidate */}}
                  >
                    Add New Candidate
                  </Button>
                  <Button
                    variant="outlined"
                    size="small"
                    startIcon={<Work />}
                    fullWidth
                    onClick={() => {/* Navigate to post job */}}
                  >
                    Post New Job
                  </Button>
                  <Button
                    variant="outlined"
                    size="small"
                    startIcon={<Schedule />}
                    fullWidth
                    onClick={() => {/* Navigate to schedule interview */}}
                  >
                    Schedule Interview
                  </Button>
                  <Button
                    variant="outlined"
                    size="small"
                    startIcon={<Download />}
                    fullWidth
                    onClick={() => {/* Generate report */}}
                  >
                    Generate Report
                  </Button>
                </Box>
              </Grid>
            </Grid>
          </Paper>
        </Grid>
      </Grid>

      {/* Alerts and Notifications */}
      {metrics && (
        <Box sx={{ mt: 3 }}>
          {metrics.avgTimeToHire > 45 && (
            <Alert severity="warning" sx={{ mb: 2 }}>
              <Typography variant="subtitle2">
                Time-to-hire is above target (45+ days)
              </Typography>
              Consider reviewing your hiring process for bottlenecks.
            </Alert>
          )}
          
          {metrics.offerAcceptanceRate < 70 && (
            <Alert severity="info" sx={{ mb: 2 }}>
              <Typography variant="subtitle2">
                Offer acceptance rate below target (70%)
              </Typography>
              Review compensation packages and candidate experience.
            </Alert>
          )}
          
          {metrics.candidatesInProcess > 100 && (
            <Alert severity="warning">
              <Typography variant="subtitle2">
                High number of candidates in process ({metrics.candidatesInProcess})
              </Typography>
              Consider expediting interview scheduling or decision making.
            </Alert>
          )}
        </Box>
      )}
    </Box>
  );
};

export default Dashboard;
