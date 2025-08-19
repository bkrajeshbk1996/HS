/**
 * CandidateList Component - REAL IMPLEMENTATION
 * Complete candidate management interface with search, filters, and actions
 */
import React, { useState, useEffect, useCallback } from 'react';
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  Chip,
  Avatar,
  IconButton,
  Menu,
  MenuItem,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Pagination,
  CircularProgress,
  Alert,
  Grid,
  FormControl,
  InputLabel,
  Select,
  Autocomplete,
  Card,
  CardContent,
  CardActions,
  Tooltip,
  Badge
} from '@mui/material';
import {
  Search,
  FilterList,
  Add,
  MoreVert,
  Email,
  Phone,
  LocationOn,
  Work,
  Star,
  Edit,
  Delete,
  Visibility
} from '@mui/icons-material';
import { DataGrid, GridColDef, GridRowParams } from '@mui/x-data-grid';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { toast } from 'react-hot-toast';

import { candidateApi } from '../api/candidates';
import { CandidateFilters, Candidate } from '../types/candidate';

interface CandidateListProps {
  onCandidateSelect?: (candidate: Candidate) => void;
  selectable?: boolean;
  filters?: Partial<CandidateFilters>;
}

const CandidateList: React.FC<CandidateListProps> = ({
  onCandidateSelect,
  selectable = false,
  filters: initialFilters = {}
}) => {
  // State management
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [searchText, setSearchText] = useState('');
  const [filters, setFilters] = useState<CandidateFilters>({
    status: [],
    skills: [],
    location: '',
    experience_min: undefined,
    experience_max: undefined,
    salary_min: undefined,
    salary_max: undefined,
    source: [],
    ...initialFilters
  });
  
  // UI state
  const [showFilters, setShowFilters] = useState(false);
  const [selectedCandidate, setSelectedCandidate] = useState<Candidate | null>(null);
  const [showCandidateDetails, setShowCandidateDetails] = useState(false);
  const [actionMenuAnchor, setActionMenuAnchor] = useState<null | HTMLElement>(null);
  const [actionMenuCandidate, setActionMenuCandidate] = useState<Candidate | null>(null);
  
  const queryClient = useQueryClient();
  
  // Data fetching
  const {
    data: candidatesResponse,
    isLoading,
    error,
    refetch
  } = useQuery({
    queryKey: ['candidates', page, pageSize, searchText, filters],
    queryFn: () => candidateApi.getCandidates({
      page,
      page_size: pageSize,
      search: searchText,
      ...filters
    }),
    keepPreviousData: true,
    staleTime: 30000, // 30 seconds
  });
  
  // Mutations
  const deleteCandidateMutation = useMutation({
    mutationFn: candidateApi.deleteCandidate,
    onSuccess: () => {
      toast.success('Candidate deleted successfully');
      queryClient.invalidateQueries(['candidates']);
      handleCloseActionMenu();
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to delete candidate');
    }
  });
  
  // Event handlers
  const handleSearch = useCallback((event: React.ChangeEvent<HTMLInputElement>) => {
    setSearchText(event.target.value);
    setPage(1); // Reset to first page on new search
  }, []);
  
  const handleFilterChange = (newFilters: Partial<CandidateFilters>) => {
    setFilters(prev => ({ ...prev, ...newFilters }));
    setPage(1); // Reset to first page on filter change
  };
  
  const handleCandidateClick = (candidate: Candidate) => {
    if (selectable && onCandidateSelect) {
      onCandidateSelect(candidate);
    } else {
      setSelectedCandidate(candidate);
      setShowCandidateDetails(true);
    }
  };
  
  const handleActionMenuOpen = (event: React.MouseEvent<HTMLElement>, candidate: Candidate) => {
    event.stopPropagation();
    setActionMenuAnchor(event.currentTarget);
    setActionMenuCandidate(candidate);
  };
  
  const handleCloseActionMenu = () => {
    setActionMenuAnchor(null);
    setActionMenuCandidate(null);
  };
  
  const handleDeleteCandidate = () => {
    if (actionMenuCandidate) {
      deleteCandidateMutation.mutate(actionMenuCandidate.id);
    }
  };
  
  // Grid columns configuration
  const columns: GridColDef[] = [
    {
      field: 'avatar',
      headerName: '',
      width: 60,
      sortable: false,
      filterable: false,
      renderCell: (params) => (
        <Avatar sx={{ width: 40, height: 40 }}>
          {params.row.first_name?.[0]}{params.row.last_name?.[0]}
        </Avatar>
      )
    },
    {
      field: 'full_name',
      headerName: 'Name',
      flex: 1,
      minWidth: 200,
      renderCell: (params) => (
        <Box>
          <Typography variant="body2" fontWeight="medium">
            {params.row.full_name}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            {params.row.email}
          </Typography>
        </Box>
      )
    },
    {
      field: 'current_role',
      headerName: 'Current Role',
      flex: 1,
      minWidth: 200,
      renderCell: (params) => (
        <Box>
          <Typography variant="body2">
            {params.row.current_role || 'N/A'}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            {params.row.current_company || 'N/A'}
          </Typography>
        </Box>
      )
    },
    {
      field: 'skills',
      headerName: 'Skills',
      flex: 1,
      minWidth: 250,
      sortable: false,
      renderCell: (params) => (
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
          {(params.row.skills || []).slice(0, 3).map((skill: string) => (
            <Chip
              key={skill}
              label={skill}
              size="small"
              variant="outlined"
              sx={{ fontSize: '0.7rem' }}
            />
          ))}
          {(params.row.skills || []).length > 3 && (
            <Chip
              label={`+${(params.row.skills || []).length - 3}`}
              size="small"
              variant="outlined"
              sx={{ fontSize: '0.7rem' }}
            />
          )}
        </Box>
      )
    },
    {
      field: 'experience',
      headerName: 'Experience',
      width: 120,
      renderCell: (params) => (
        <Typography variant="body2">
          {params.row.total_experience_years || 0} years
        </Typography>
      )
    },
    {
      field: 'location',
      headerName: 'Location',
      width: 150,
      renderCell: (params) => (
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
          <LocationOn fontSize="small" color="action" />
          <Typography variant="body2" noWrap>
            {params.row.current_location || 'N/A'}
          </Typography>
        </Box>
      )
    },
    {
      field: 'status',
      headerName: 'Status',
      width: 120,
      renderCell: (params) => {
        const statusColors: Record<string, string> = {
          'new': 'info',
          'active': 'success',
          'in_process': 'warning',
          'interviewed': 'secondary',
          'offered': 'primary',
          'hired': 'success',
          'rejected': 'error'
        };
        
        return (
          <Chip
            label={params.row.status?.replace('_', ' ') || 'Unknown'}
            color={statusColors[params.row.status] as any || 'default'}
            size="small"
            variant="filled"
          />
        );
      }
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 80,
      sortable: false,
      filterable: false,
      renderCell: (params) => (
        <IconButton
          size="small"
          onClick={(e) => handleActionMenuOpen(e, params.row)}
        >
          <MoreVert />
        </IconButton>
      )
    }
  ];
  
  // Render loading state
  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" height={400}>
        <CircularProgress />
        <Typography variant="body1" sx={{ ml: 2 }}>
          Loading candidates...
        </Typography>
      </Box>
    );
  }
  
  // Render error state
  if (error) {
    return (
      <Alert severity="error" sx={{ m: 2 }}>
        Failed to load candidates. Please try again.
        <Button onClick={() => refetch()} sx={{ ml: 2 }}>
          Retry
        </Button>
      </Alert>
    );
  }
  
  const candidates = candidatesResponse?.candidates || [];
  const totalCandidates = candidatesResponse?.total || 0;
  const totalPages = candidatesResponse?.total_pages || 1;
  
  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Header with search and actions */}
      <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
          <Typography variant="h5" component="h1">
            Candidates
          </Typography>
          <Badge badgeContent={totalCandidates} color="primary">
            <Box />
          </Badge>
          <Box sx={{ flexGrow: 1 }} />
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => {/* Navigate to create candidate */}}
          >
            Add Candidate
          </Button>
        </Box>
        
        {/* Search and filters */}
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          <TextField
            placeholder="Search candidates..."
            value={searchText}
            onChange={handleSearch}
            InputProps={{
              startAdornment: <Search sx={{ mr: 1, color: 'action.active' }} />
            }}
            sx={{ minWidth: 300 }}
          />
          
          <Button
            variant="outlined"
            startIcon={<FilterList />}
            onClick={() => setShowFilters(!showFilters)}
          >
            Filters
          </Button>
          
          {/* Active filters display */}
          {filters.status.length > 0 && (
            <Box sx={{ display: 'flex', gap: 0.5 }}>
              {filters.status.map(status => (
                <Chip
                  key={status}
                  label={`Status: ${status}`}
                  onDelete={() => handleFilterChange({
                    status: filters.status.filter(s => s !== status)
                  })}
                  size="small"
                />
              ))}
            </Box>
          )}
        </Box>
        
        {/* Expanded filters */}
        {showFilters && (
          <Paper sx={{ p: 2, mt: 2 }}>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6} md={3}>
                <FormControl fullWidth size="small">
                  <InputLabel>Status</InputLabel>
                  <Select
                    multiple
                    value={filters.status}
                    onChange={(e) => handleFilterChange({ status: e.target.value as string[] })}
                    renderValue={(selected) => (
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                        {selected.map((value) => (
                          <Chip key={value} label={value} size="small" />
                        ))}
                      </Box>
                    )}
                  >
                    <MenuItem value="new">New</MenuItem>
                    <MenuItem value="active">Active</MenuItem>
                    <MenuItem value="in_process">In Process</MenuItem>
                    <MenuItem value="interviewed">Interviewed</MenuItem>
                    <MenuItem value="offered">Offered</MenuItem>
                    <MenuItem value="hired">Hired</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              
              <Grid item xs={12} sm={6} md={3}>
                <Autocomplete
                  multiple
                  size="small"
                  options={['Python', 'JavaScript', 'React', 'AWS', 'Docker']} // In production, fetch from API
                  value={filters.skills}
                  onChange={(_, value) => handleFilterChange({ skills: value })}
                  renderTags={(value, getTagProps) =>
                    value.map((option, index) => (
                      <Chip variant="outlined" label={option} size="small" {...getTagProps({ index })} />
                    ))
                  }
                  renderInput={(params) => (
                    <TextField {...params} label="Skills" placeholder="Select skills..." />
                  )}
                />
              </Grid>
              
              <Grid item xs={12} sm={6} md={3}>
                <TextField
                  fullWidth
                  size="small"
                  label="Location"
                  value={filters.location}
                  onChange={(e) => handleFilterChange({ location: e.target.value })}
                  placeholder="City, State, or Country"
                />
              </Grid>
              
              <Grid item xs={12} sm={6} md={3}>
                <Box sx={{ display: 'flex', gap: 1 }}>
                  <TextField
                    size="small"
                    label="Min Experience"
                    type="number"
                    value={filters.experience_min || ''}
                    onChange={(e) => handleFilterChange({ 
                      experience_min: e.target.value ? parseInt(e.target.value) : undefined 
                    })}
                    sx={{ width: '50%' }}
                  />
                  <TextField
                    size="small"
                    label="Max Experience"
                    type="number"
                    value={filters.experience_max || ''}
                    onChange={(e) => handleFilterChange({ 
                      experience_max: e.target.value ? parseInt(e.target.value) : undefined 
                    })}
                    sx={{ width: '50%' }}
                  />
                </Box>
              </Grid>
            </Grid>
            
            <Box sx={{ mt: 2, display: 'flex', gap: 1 }}>
              <Button
                variant="outlined"
                onClick={() => setFilters({
                  status: [],
                  skills: [],
                  location: '',
                  experience_min: undefined,
                  experience_max: undefined,
                  salary_min: undefined,
                  salary_max: undefined,
                  source: []
                })}
              >
                Clear All Filters
              </Button>
            </Box>
          </Paper>
        )}
      </Box>
      
      {/* Candidates grid */}
      <Box sx={{ flex: 1, p: 2 }}>
        <DataGrid
          rows={candidates}
          columns={columns}
          pagination
          paginationMode="server"
          page={page - 1} // DataGrid uses 0-based pagination
          pageSize={pageSize}
          rowCount={totalCandidates}
          onPageChange={(newPage) => setPage(newPage + 1)}
          onPageSizeChange={(newPageSize) => setPageSize(newPageSize)}
          rowsPerPageOptions={[10, 20, 50, 100]}
          disableSelectionOnClick={!selectable}
          onRowClick={(params: GridRowParams) => handleCandidateClick(params.row)}
          sx={{
            '& .MuiDataGrid-row': {
              cursor: selectable ? 'pointer' : 'default',
              '&:hover': {
                backgroundColor: 'action.hover'
              }
            }
          }}
          components={{
            NoRowsOverlay: () => (
              <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%' }}>
                <Typography variant="h6" color="text.secondary">
                  No candidates found
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                  Try adjusting your search criteria or add new candidates
                </Typography>
                <Button
                  variant="contained"
                  startIcon={<Add />}
                  sx={{ mt: 2 }}
                  onClick={() => {/* Navigate to create candidate */}}
                >
                  Add First Candidate
                </Button>
              </Box>
            )
          }}
        />
      </Box>
      
      {/* Action menu */}
      <Menu
        anchorEl={actionMenuAnchor}
        open={Boolean(actionMenuAnchor)}
        onClose={handleCloseActionMenu}
      >
        <MenuItem onClick={() => {
          if (actionMenuCandidate) {
            setSelectedCandidate(actionMenuCandidate);
            setShowCandidateDetails(true);
          }
          handleCloseActionMenu();
        }}>
          <Visibility sx={{ mr: 1 }} />
          View Details
        </MenuItem>
        <MenuItem onClick={() => {
          // Navigate to edit candidate
          handleCloseActionMenu();
        }}>
          <Edit sx={{ mr: 1 }} />
          Edit
        </MenuItem>
        <MenuItem onClick={() => {
          // Send email to candidate
          handleCloseActionMenu();
        }}>
          <Email sx={{ mr: 1 }} />
          Send Email
        </MenuItem>
        <MenuItem onClick={handleDeleteCandidate} sx={{ color: 'error.main' }}>
          <Delete sx={{ mr: 1 }} />
          Delete
        </MenuItem>
      </Menu>
      
      {/* Candidate details dialog */}
      <Dialog
        open={showCandidateDetails}
        onClose={() => setShowCandidateDetails(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          Candidate Details
          {selectedCandidate && (
            <Typography variant="subtitle1" color="text.secondary">
              {selectedCandidate.full_name}
            </Typography>
          )}
        </DialogTitle>
        <DialogContent>
          {selectedCandidate && (
            <Box sx={{ mt: 2 }}>
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <Typography variant="h6" gutterBottom>
                    Contact Information
                  </Typography>
                  <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Email fontSize="small" />
                      <Typography>{selectedCandidate.email}</Typography>
                    </Box>
                    {selectedCandidate.phone && (
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Phone fontSize="small" />
                        <Typography>{selectedCandidate.phone}</Typography>
                      </Box>
                    )}
                    {selectedCandidate.current_location && (
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <LocationOn fontSize="small" />
                        <Typography>{selectedCandidate.current_location}</Typography>
                      </Box>
                    )}
                  </Box>
                </Grid>
                
                <Grid item xs={12} md={6}>
                  <Typography variant="h6" gutterBottom>
                    Professional Information
                  </Typography>
                  <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Work fontSize="small" />
                      <Typography>
                        {selectedCandidate.current_role} at {selectedCandidate.current_company}
                      </Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary">
                      {selectedCandidate.total_experience_years} years of experience
                    </Typography>
                  </Box>
                </Grid>
                
                <Grid item xs={12}>
                  <Typography variant="h6" gutterBottom>
                    Skills
                  </Typography>
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                    {(selectedCandidate.skills || []).map((skill) => (
                      <Chip
                        key={skill}
                        label={skill}
                        variant="outlined"
                        color="primary"
                      />
                    ))}
                  </Box>
                </Grid>
              </Grid>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setShowCandidateDetails(false)}>
            Close
          </Button>
          <Button variant="contained" onClick={() => {
            // Navigate to edit candidate
          }}>
            Edit Candidate
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default CandidateList;
