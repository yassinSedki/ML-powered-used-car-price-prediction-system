import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import styled from 'styled-components';
import { apiService, formatPrice } from '../services/api';

const HomeContainer = styled.div`
  min-height: calc(100vh - ${props => props.theme.spacing.header} - ${props => props.theme.spacing.footer});
`;

const HeroSection = styled.section`
  background: ${props => props.theme.colors.gradient.primary};
  color: white;
  padding: ${props => props.theme.spacing['4xl']} 0;
  text-align: center;
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M 10 0 L 0 0 0 10" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="0.5"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)"/></svg>');
    opacity: 0.3;
  }
`;

const HeroContent = styled.div`
  max-width: ${props => props.theme.spacing.container};
  margin: 0 auto;
  padding: 0 ${props => props.theme.spacing.lg};
  position: relative;
  z-index: 1;
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    padding: 0 ${props => props.theme.spacing.md};
  }
`;

const HeroTitle = styled.h1`
  font-size: ${props => props.theme.typography.fontSize['5xl']};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
  margin-bottom: ${props => props.theme.spacing.lg};
  line-height: ${props => props.theme.typography.lineHeight.tight};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    font-size: ${props => props.theme.typography.fontSize['3xl']};
  }
`;

const HeroSubtitle = styled.p`
  font-size: ${props => props.theme.typography.fontSize.xl};
  margin-bottom: ${props => props.theme.spacing['2xl']};
  opacity: 0.9;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    font-size: ${props => props.theme.typography.fontSize.lg};
  }
`;

const CTAButton = styled(Link)`
  display: inline-flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  background: white;
  color: ${props => props.theme.colors.primary[600]};
  padding: ${props => props.theme.spacing.lg} ${props => props.theme.spacing['2xl']};
  border-radius: ${props => props.theme.borderRadius.xl};
  font-size: ${props => props.theme.typography.fontSize.lg};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  text-decoration: none;
  transition: all ${props => props.theme.transitions.normal};
  box-shadow: ${props => props.theme.shadows.lg};
  
  &:hover {
    transform: translateY(-4px);
    box-shadow: ${props => props.theme.shadows.xl};
    background: ${props => props.theme.colors.backgroundSecondary};
  }
  
  &:active {
    transform: translateY(-2px);
  }
`;

const FeaturesSection = styled.section`
  padding: ${props => props.theme.spacing['4xl']} 0;
  background: ${props => props.theme.colors.backgroundSecondary};
`;

const SectionContainer = styled.div`
  max-width: ${props => props.theme.spacing.container};
  margin: 0 auto;
  padding: 0 ${props => props.theme.spacing.lg};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    padding: 0 ${props => props.theme.spacing.md};
  }
`;

const SectionTitle = styled.h2`
  font-size: ${props => props.theme.typography.fontSize['3xl']};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
  text-align: center;
  margin-bottom: ${props => props.theme.spacing['2xl']};
  color: ${props => props.theme.colors.text.primary};
`;

const FeaturesGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: ${props => props.theme.spacing['2xl']};
  margin-top: ${props => props.theme.spacing['2xl']};
`;

const FeatureCard = styled.div`
  background: white;
  padding: ${props => props.theme.spacing['2xl']};
  border-radius: ${props => props.theme.borderRadius['2xl']};
  box-shadow: ${props => props.theme.shadows.md};
  text-align: center;
  transition: all ${props => props.theme.transitions.normal};
  
  &:hover {
    transform: translateY(-8px);
    box-shadow: ${props => props.theme.shadows.xl};
  }
`;

const FeatureIcon = styled.div`
  width: 80px;
  height: 80px;
  background: ${props => props.theme.colors.gradient.primary};
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto ${props => props.theme.spacing.lg};
  font-size: 2rem;
  color: white;
`;

const FeatureTitle = styled.h3`
  font-size: ${props => props.theme.typography.fontSize.xl};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  margin-bottom: ${props => props.theme.spacing.md};
  color: ${props => props.theme.colors.text.primary};
`;

const FeatureDescription = styled.p`
  color: ${props => props.theme.colors.text.secondary};
  line-height: ${props => props.theme.typography.lineHeight.relaxed};
`;

const StatsSection = styled.section`
  padding: ${props => props.theme.spacing['3xl']} 0;
  background: white;
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: ${props => props.theme.spacing.xl};
  text-align: center;
`;

const StatCard = styled.div`
  padding: ${props => props.theme.spacing.xl};
`;

const StatNumber = styled.div`
  font-size: ${props => props.theme.typography.fontSize['4xl']};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
  color: ${props => props.theme.colors.primary[600]};
  margin-bottom: ${props => props.theme.spacing.sm};
`;

const StatLabel = styled.div`
  color: ${props => props.theme.colors.text.secondary};
  font-weight: ${props => props.theme.typography.fontWeight.medium};
`;

const DemoSection = styled.section`
  padding: ${props => props.theme.spacing['4xl']} 0;
  background: ${props => props.theme.colors.backgroundTertiary};
`;

const DemoCard = styled.div`
  background: white;
  border-radius: ${props => props.theme.borderRadius['2xl']};
  padding: ${props => props.theme.spacing['2xl']};
  box-shadow: ${props => props.theme.shadows.lg};
  max-width: 600px;
  margin: 0 auto;
`;

const DemoTitle = styled.h3`
  font-size: ${props => props.theme.typography.fontSize['2xl']};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  margin-bottom: ${props => props.theme.spacing.lg};
  text-align: center;
  color: ${props => props.theme.colors.text.primary};
`;

const DemoExample = styled.div`
  background: ${props => props.theme.colors.backgroundSecondary};
  border-radius: ${props => props.theme.borderRadius.lg};
  padding: ${props => props.theme.spacing.lg};
  margin-bottom: ${props => props.theme.spacing.lg};
`;

const DemoLabel = styled.div`
  font-weight: ${props => props.theme.typography.fontWeight.medium};
  color: ${props => props.theme.colors.text.secondary};
  margin-bottom: ${props => props.theme.spacing.xs};
`;

const DemoValue = styled.div`
  font-size: ${props => props.theme.typography.fontSize.lg};
  color: ${props => props.theme.colors.text.primary};
`;

const DemoPrice = styled.div`
  text-align: center;
  padding: ${props => props.theme.spacing.lg};
  background: ${props => props.theme.colors.gradient.success};
  color: white;
  border-radius: ${props => props.theme.borderRadius.lg};
  font-size: ${props => props.theme.typography.fontSize['2xl']};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
`;

interface HomePageProps {}

const HomePage: React.FC<HomePageProps> = () => {
  const [modelInfo, setModelInfo] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  
  useEffect(() => {
    const fetchModelInfo = async () => {
      try {
        const info = await apiService.getModelInfo();
        setModelInfo(info);
      } catch (error) {
        console.error('Failed to fetch model info:', error);
      } finally {
        setIsLoading(false);
      }
    };
    
    fetchModelInfo();
  }, []);
  
  const features = [
    {
      icon: 'fas fa-brain',
      title: 'AI-Powered Predictions',
      description: 'Advanced machine learning algorithms trained on comprehensive automotive data to provide accurate price estimates.'
    },
    {
      icon: 'fas fa-bolt',
      title: 'Instant Results',
      description: 'Get price predictions in seconds with our optimized API and real-time processing capabilities.'
    },
    {
      icon: 'fas fa-chart-line',
      title: 'Market Analysis',
      description: 'Comprehensive analysis considering brand, model, year, mileage, condition, and current market trends.'
    },
    {
      icon: 'fas fa-shield-alt',
      title: 'Reliable & Accurate',
      description: 'High accuracy predictions with confidence scores and price ranges based on extensive training data.'
    },
    {
      icon: 'fas fa-mobile-alt',
      title: 'Mobile Friendly',
      description: 'Responsive design that works perfectly on all devices - desktop, tablet, and mobile.'
    },
    {
      icon: 'fas fa-api',
      title: 'Developer API',
      description: 'RESTful API with comprehensive documentation for integration into your own applications.'
    }
  ];
  
  const stats = [
    { number: '50K+', label: 'Cars Analyzed' },
    { number: '95%', label: 'Accuracy Rate' },
    { number: '<1s', label: 'Response Time' },
    { number: '24/7', label: 'Availability' }
  ];
  
  const demoExample = {
    brand: 'Toyota',
    model: 'Camry',
    year: 2020,
    mileage: '45,000 miles',
    condition: 'Excellent',
    estimatedPrice: 24500
  };
  
  return (
    <HomeContainer>
      <HeroSection>
        <HeroContent>
          <HeroTitle>
            AI-Powered Used Car Price Prediction
          </HeroTitle>
          <HeroSubtitle>
            Get accurate market valuations for used cars using advanced machine learning. 
            Simply enter your car details and receive an instant price estimate.
          </HeroSubtitle>
          <CTAButton to="/predict">
            <i className="fas fa-calculator" />
            Start Price Prediction
          </CTAButton>
        </HeroContent>
      </HeroSection>
      
      <FeaturesSection>
        <SectionContainer>
          <SectionTitle>Why Choose CarPredictor?</SectionTitle>
          <FeaturesGrid>
            {features.map((feature, index) => (
              <FeatureCard key={index}>
                <FeatureIcon>
                  <i className={feature.icon} />
                </FeatureIcon>
                <FeatureTitle>{feature.title}</FeatureTitle>
                <FeatureDescription>{feature.description}</FeatureDescription>
              </FeatureCard>
            ))}
          </FeaturesGrid>
        </SectionContainer>
      </FeaturesSection>
      
      <StatsSection>
        <SectionContainer>
          <SectionTitle>Trusted by Thousands</SectionTitle>
          <StatsGrid>
            {stats.map((stat, index) => (
              <StatCard key={index}>
                <StatNumber>{stat.number}</StatNumber>
                <StatLabel>{stat.label}</StatLabel>
              </StatCard>
            ))}
          </StatsGrid>
        </SectionContainer>
      </StatsSection>
      
      <DemoSection>
        <SectionContainer>
          <SectionTitle>See It In Action</SectionTitle>
          <DemoCard>
            <DemoTitle>Example Prediction</DemoTitle>
            <DemoExample>
              <DemoLabel>Vehicle</DemoLabel>
              <DemoValue>{demoExample.year} {demoExample.brand} {demoExample.model}</DemoValue>
            </DemoExample>
            <DemoExample>
              <DemoLabel>Mileage</DemoLabel>
              <DemoValue>{demoExample.mileage}</DemoValue>
            </DemoExample>
            <DemoExample>
              <DemoLabel>Condition</DemoLabel>
              <DemoValue>{demoExample.condition}</DemoValue>
            </DemoExample>
            <DemoPrice>
              Estimated Value: {formatPrice(demoExample.estimatedPrice)}
            </DemoPrice>
          </DemoCard>
        </SectionContainer>
      </DemoSection>
    </HomeContainer>
  );
};

export default HomePage;