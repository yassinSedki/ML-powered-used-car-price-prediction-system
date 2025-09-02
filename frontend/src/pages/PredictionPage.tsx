import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import styled from 'styled-components';
import { toast } from 'react-toastify';
import { apiService, CarPredictionRequest, PredictionResult, formatPrice } from '../services/api';

const PageContainer = styled.div`
  min-height: calc(100vh - ${props => props.theme.spacing.header});
  padding: ${props => props.theme.spacing['2xl']} 0;
  background: ${props => props.theme.colors.backgroundSecondary};
`;

const Container = styled.div`
  max-width: ${props => props.theme.spacing.container};
  margin: 0 auto;
  padding: 0 ${props => props.theme.spacing.lg};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    padding: 0 ${props => props.theme.spacing.md};
  }
`;

const PageTitle = styled.h1`
  font-size: ${props => props.theme.typography.fontSize['4xl']};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
  text-align: center;
  margin-bottom: ${props => props.theme.spacing.lg};
  color: ${props => props.theme.colors.text.primary};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    font-size: ${props => props.theme.typography.fontSize['3xl']};
  }
`;

const PageSubtitle = styled.p`
  font-size: ${props => props.theme.typography.fontSize.lg};
  text-align: center;
  color: ${props => props.theme.colors.text.secondary};
  margin-bottom: ${props => props.theme.spacing['3xl']};
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
`;

const ContentGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: ${props => props.theme.spacing['2xl']};
  
  @media (max-width: ${props => props.theme.breakpoints.lg}) {
    grid-template-columns: 1fr;
  }
`;

const FormCard = styled.div`
  background: white;
  border-radius: ${props => props.theme.borderRadius['2xl']};
  padding: ${props => props.theme.spacing['2xl']};
  box-shadow: ${props => props.theme.shadows.lg};
  height: fit-content;
`;

const FormTitle = styled.h2`
  font-size: ${props => props.theme.typography.fontSize['2xl']};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  margin-bottom: ${props => props.theme.spacing.lg};
  color: ${props => props.theme.colors.text.primary};
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
`;

const Form = styled.form`
  display: flex;
  flex-direction: column;
  gap: ${props => props.theme.spacing.lg};
`;

const FormRow = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: ${props => props.theme.spacing.md};
  
  @media (max-width: ${props => props.theme.breakpoints.sm}) {
    grid-template-columns: 1fr;
  }
`;

const FormGroup = styled.div`
  display: flex;
  flex-direction: column;
  gap: ${props => props.theme.spacing.xs};
`;

const Label = styled.label`
  font-weight: ${props => props.theme.typography.fontWeight.medium};
  color: ${props => props.theme.colors.text.primary};
  font-size: ${props => props.theme.typography.fontSize.sm};
`;

const Input = styled.input<{ hasError?: boolean }>`
  padding: ${props => props.theme.components.input.sizes.md.padding};
  border: 2px solid ${props => props.hasError 
    ? props.theme.colors.error 
    : props.theme.colors.border.light};
  border-radius: ${props => props.theme.components.input.sizes.md.borderRadius};
  font-size: ${props => props.theme.components.input.sizes.md.fontSize};
  transition: all ${props => props.theme.transitions.fast};
  
  &:focus {
    outline: none;
    border-color: ${props => props.theme.colors.primary[500]};
    box-shadow: 0 0 0 3px ${props => props.theme.colors.primary[100]};
  }
  
  &::placeholder {
    color: ${props => props.theme.colors.text.tertiary};
  }
`;

const Select = styled.select<{ hasError?: boolean }>`
  padding: ${props => props.theme.components.input.sizes.md.padding};
  border: 2px solid ${props => props.hasError 
    ? props.theme.colors.error 
    : props.theme.colors.border.light};
  border-radius: ${props => props.theme.components.input.sizes.md.borderRadius};
  font-size: ${props => props.theme.components.input.sizes.md.fontSize};
  background: white;
  transition: all ${props => props.theme.transitions.fast};
  
  &:focus {
    outline: none;
    border-color: ${props => props.theme.colors.primary[500]};
    box-shadow: 0 0 0 3px ${props => props.theme.colors.primary[100]};
  }
`;

const ErrorMessage = styled.span`
  color: ${props => props.theme.colors.error};
  font-size: ${props => props.theme.typography.fontSize.sm};
  margin-top: ${props => props.theme.spacing.xs};
`;

const SubmitButton = styled.button<{ isLoading?: boolean }>`
  background: ${props => props.isLoading 
    ? props.theme.colors.secondary[400] 
    : props.theme.colors.gradient.primary};
  color: white;
  padding: ${props => props.theme.components.button.sizes.lg.padding};
  border: none;
  border-radius: ${props => props.theme.components.button.sizes.lg.borderRadius};
  font-size: ${props => props.theme.components.button.sizes.lg.fontSize};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  cursor: ${props => props.isLoading ? 'not-allowed' : 'pointer'};
  transition: all ${props => props.theme.transitions.normal};
  display: flex;
  align-items: center;
  justify-content: center;
  gap: ${props => props.theme.spacing.sm};
  
  &:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: ${props => props.theme.shadows.lg};
  }
  
  &:active:not(:disabled) {
    transform: translateY(0);
  }
  
  &:disabled {
    opacity: 0.7;
  }
`;

const ResultsCard = styled.div`
  background: white;
  border-radius: ${props => props.theme.borderRadius['2xl']};
  padding: ${props => props.theme.spacing['2xl']};
  box-shadow: ${props => props.theme.shadows.lg};
  height: fit-content;
`;

const ResultsTitle = styled.h2`
  font-size: ${props => props.theme.typography.fontSize['2xl']};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  margin-bottom: ${props => props.theme.spacing.lg};
  color: ${props => props.theme.colors.text.primary};
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
`;

const PriceDisplay = styled.div`
  text-align: center;
  padding: ${props => props.theme.spacing['2xl']};
  background: ${props => props.theme.colors.gradient.success};
  border-radius: ${props => props.theme.borderRadius.xl};
  margin-bottom: ${props => props.theme.spacing.lg};
`;

const PriceLabel = styled.div`
  color: white;
  font-size: ${props => props.theme.typography.fontSize.lg};
  margin-bottom: ${props => props.theme.spacing.sm};
  opacity: 0.9;
`;

const PriceValue = styled.div`
  color: white;
  font-size: ${props => props.theme.typography.fontSize['4xl']};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
`;

const ResultDetails = styled.div`
  display: flex;
  flex-direction: column;
  gap: ${props => props.theme.spacing.md};
`;

const ResultItem = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: ${props => props.theme.spacing.md};
  background: ${props => props.theme.colors.backgroundSecondary};
  border-radius: ${props => props.theme.borderRadius.lg};
`;

const ResultLabel = styled.span`
  color: ${props => props.theme.colors.text.secondary};
  font-weight: ${props => props.theme.typography.fontWeight.medium};
`;

const ResultValue = styled.span`
  color: ${props => props.theme.colors.text.primary};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
`;

const EmptyState = styled.div`
  text-align: center;
  padding: ${props => props.theme.spacing['3xl']};
  color: ${props => props.theme.colors.text.secondary};
  
  i {
    font-size: 4rem;
    margin-bottom: ${props => props.theme.spacing.lg};
    opacity: 0.5;
  }
  
  h3 {
    font-size: ${props => props.theme.typography.fontSize.xl};
    margin-bottom: ${props => props.theme.spacing.sm};
  }
  
  p {
    font-size: ${props => props.theme.typography.fontSize.base};
  }
`;

const LoadingSpinner = styled.div`
  width: 20px;
  height: 20px;
  border: 2px solid transparent;
  border-top: 2px solid currentColor;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  
  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
`;

interface FormData extends CarPredictionRequest {}

const PredictionPage: React.FC = () => {
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  
  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
    watch
  } = useForm<FormData>();
  
  const onSubmit = async (data: FormData) => {
    setIsLoading(true);
    try {
      const response = await apiService.predictCarPrice(data);
      
      if (response.success && response.result) {
        setPrediction(response.result);
        toast.success('Price prediction completed successfully!');
      } else {
        toast.error(response.error || 'Failed to get prediction');
      }
    } catch (error) {
      console.error('Prediction error:', error);
      toast.error('Failed to get price prediction. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };
  
  const handleReset = () => {
    reset();
    setPrediction(null);
  };
  
  const currentYear = new Date().getFullYear();
  
  return (
    <PageContainer>
      <Container>
        <PageTitle>Car Price Prediction</PageTitle>
        <PageSubtitle>
          Enter your car details below to get an accurate price estimate using our AI-powered prediction model.
        </PageSubtitle>
        
        <ContentGrid>
          <FormCard>
            <FormTitle>
              <i className="fas fa-car" />
              Vehicle Information
            </FormTitle>
            
            <Form onSubmit={handleSubmit(onSubmit)}>
              <FormRow>
                <FormGroup>
                  <Label htmlFor="brand">Brand *</Label>
                  <Input
                    id="brand"
                    type="text"
                    placeholder="e.g., Toyota, Honda, BMW"
                    hasError={!!errors.brand}
                    {...register('brand', { 
                      required: 'Brand is required',
                      minLength: { value: 2, message: 'Brand must be at least 2 characters' }
                    })}
                  />
                  {errors.brand && <ErrorMessage>{errors.brand.message}</ErrorMessage>}
                </FormGroup>
                
                <FormGroup>
                  <Label htmlFor="model">Model *</Label>
                  <Input
                    id="model"
                    type="text"
                    placeholder="e.g., Camry, Civic, X3"
                    hasError={!!errors.model}
                    {...register('model', { 
                      required: 'Model is required',
                      minLength: { value: 1, message: 'Model is required' }
                    })}
                  />
                  {errors.model && <ErrorMessage>{errors.model.message}</ErrorMessage>}
                </FormGroup>
              </FormRow>
              
              <FormRow>
                <FormGroup>
                  <Label htmlFor="model_year">Year *</Label>
                  <Input
                    id="model_year"
                    type="number"
                    placeholder={currentYear.toString()}
                    hasError={!!errors.model_year}
                    {...register('model_year', { 
                      required: 'Year is required',
                      min: { value: 1990, message: 'Year must be 1990 or later' },
                      max: { value: currentYear + 1, message: `Year cannot be later than ${currentYear + 1}` },
                      valueAsNumber: true
                    })}
                  />
                  {errors.model_year && <ErrorMessage>{errors.model_year.message}</ErrorMessage>}
                </FormGroup>
                
                <FormGroup>
                  <Label htmlFor="milage">Mileage *</Label>
                  <Input
                    id="milage"
                    type="number"
                    placeholder="e.g., 45000"
                    hasError={!!errors.milage}
                    {...register('milage', { 
                      required: 'Mileage is required',
                      min: { value: 0, message: 'Mileage must be positive' },
                      max: { value: 1000000, message: 'Mileage seems too high' },
                      valueAsNumber: true
                    })}
                  />
                  {errors.milage && <ErrorMessage>{errors.milage.message}</ErrorMessage>}
                </FormGroup>
              </FormRow>
              
              <FormRow>
                <FormGroup>
                  <Label htmlFor="fuel_type">Fuel Type *</Label>
                  <Select
                    id="fuel_type"
                    hasError={!!errors.fuel_type}
                    {...register('fuel_type', { required: 'Fuel type is required' })}
                  >
                    <option value="">Select fuel type</option>
                    <option value="Petrol">Petrol</option>
                    <option value="Diesel">Diesel</option>
                    <option value="CNG">CNG</option>
                    <option value="LPG">LPG</option>
                    <option value="Electric">Electric</option>
                    <option value="Hybrid">Hybrid</option>
                  </Select>
                  {errors.fuel_type && <ErrorMessage>{errors.fuel_type.message}</ErrorMessage>}
                </FormGroup>
                
                <FormGroup>
                  <Label htmlFor="transmission">Transmission *</Label>
                  <Select
                    id="transmission"
                    hasError={!!errors.transmission}
                    {...register('transmission', { required: 'Transmission is required' })}
                  >
                    <option value="">Select transmission</option>
                    <option value="Automatic">Automatic</option>
                    <option value="Manual">Manual</option>
                  </Select>
                  {errors.transmission && <ErrorMessage>{errors.transmission.message}</ErrorMessage>}
                </FormGroup>
              </FormRow>
              
              <FormGroup>
                <Label htmlFor="engine">Engine *</Label>
                <Input
                  id="engine"
                  type="text"
                  placeholder="e.g., 2.5L 203.0HP, V6 3.5L"
                  hasError={!!errors.engine}
                  {...register('engine', { 
                    required: 'Engine information is required',
                    minLength: { value: 3, message: 'Engine info must be at least 3 characters' }
                  })}
                />
                {errors.engine && <ErrorMessage>{errors.engine.message}</ErrorMessage>}
              </FormGroup>
              
              <FormRow>
                <FormGroup>
                  <Label htmlFor="ext_col">Exterior Color *</Label>
                  <Input
                    id="ext_col"
                    type="text"
                    placeholder="e.g., White, Black, Silver"
                    hasError={!!errors.ext_col}
                    {...register('ext_col', { required: 'Exterior color is required' })}
                  />
                  {errors.ext_col && <ErrorMessage>{errors.ext_col.message}</ErrorMessage>}
                </FormGroup>
                
                <FormGroup>
                  <Label htmlFor="int_col">Interior Color *</Label>
                  <Input
                    id="int_col"
                    type="text"
                    placeholder="e.g., Black, Beige, Gray"
                    hasError={!!errors.int_col}
                    {...register('int_col', { required: 'Interior color is required' })}
                  />
                  {errors.int_col && <ErrorMessage>{errors.int_col.message}</ErrorMessage>}
                </FormGroup>
              </FormRow>
              
              <FormRow>
                <FormGroup>
                  <Label htmlFor="accident">Accident History *</Label>
                  <Select
                    id="accident"
                    hasError={!!errors.accident}
                    {...register('accident', { required: 'Accident history is required' })}
                  >
                    <option value="">Select accident history</option>
                    <option value="None reported">None reported</option>
                    <option value="At least 1 accident or damage reported">At least 1 accident or damage reported</option>
                    <option value="Unknown">Unknown</option>
                  </Select>
                  {errors.accident && <ErrorMessage>{errors.accident.message}</ErrorMessage>}
                </FormGroup>
                
                <FormGroup>
                  <Label htmlFor="clean_title">Clean Title *</Label>
                  <Select
                    id="clean_title"
                    hasError={!!errors.clean_title}
                    {...register('clean_title', { required: 'Clean title status is required' })}
                  >
                    <option value="">Select title status</option>
                    <option value="Yes">Yes</option>
                    <option value="No">No</option>
                  </Select>
                  {errors.clean_title && <ErrorMessage>{errors.clean_title.message}</ErrorMessage>}
                </FormGroup>
              </FormRow>
              
              <FormRow>
                <SubmitButton type="submit" disabled={isLoading} isLoading={isLoading}>
                  {isLoading ? (
                    <>
                      <LoadingSpinner />
                      Predicting...
                    </>
                  ) : (
                    <>
                      <i className="fas fa-calculator" />
                      Get Price Prediction
                    </>
                  )}
                </SubmitButton>
                
                <SubmitButton type="button" onClick={handleReset} disabled={isLoading}>
                  <i className="fas fa-redo" />
                  Reset Form
                </SubmitButton>
              </FormRow>
            </Form>
          </FormCard>
          
          <ResultsCard>
            <ResultsTitle>
              <i className="fas fa-chart-line" />
              Prediction Results
            </ResultsTitle>
            
            {prediction ? (
              <>
                <PriceDisplay>
                  <PriceLabel>Estimated Market Value</PriceLabel>
                  <PriceValue>{formatPrice(prediction.predicted_price)}</PriceValue>
                </PriceDisplay>
                
                <ResultDetails>
                  {prediction.confidence_score && (
                    <ResultItem>
                      <ResultLabel>Confidence Score</ResultLabel>
                      <ResultValue>{(prediction.confidence_score * 100).toFixed(1)}%</ResultValue>
                    </ResultItem>
                  )}
                  
                  {prediction.price_range && (
                    <ResultItem>
                      <ResultLabel>Price Range</ResultLabel>
                      <ResultValue>
                        {formatPrice(prediction.price_range.min)} - {formatPrice(prediction.price_range.max)}
                      </ResultValue>
                    </ResultItem>
                  )}
                  
                  <ResultItem>
                    <ResultLabel>Model Version</ResultLabel>
                    <ResultValue>{prediction.model_version}</ResultValue>
                  </ResultItem>
                  
                  <ResultItem>
                    <ResultLabel>Prediction Time</ResultLabel>
                    <ResultValue>
                      {new Date(prediction.prediction_timestamp).toLocaleString()}
                    </ResultValue>
                  </ResultItem>
                </ResultDetails>
              </>
            ) : (
              <EmptyState>
                <i className="fas fa-chart-bar" />
                <h3>No Prediction Yet</h3>
                <p>Fill out the form and click "Get Price Prediction" to see your car's estimated value.</p>
              </EmptyState>
            )}
          </ResultsCard>
        </ContentGrid>
      </Container>
    </PageContainer>
  );
};

export default PredictionPage;