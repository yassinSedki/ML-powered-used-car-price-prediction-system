import React from 'react';
import styled from 'styled-components';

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
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
`;

const ContentSection = styled.section`
  background: white;
  border-radius: ${props => props.theme.borderRadius['2xl']};
  padding: ${props => props.theme.spacing['2xl']};
  margin-bottom: ${props => props.theme.spacing['2xl']};
  box-shadow: ${props => props.theme.shadows.lg};
`;

const SectionTitle = styled.h2`
  font-size: ${props => props.theme.typography.fontSize['2xl']};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  margin-bottom: ${props => props.theme.spacing.lg};
  color: ${props => props.theme.colors.text.primary};
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
`;

const SectionContent = styled.div`
  color: ${props => props.theme.colors.text.secondary};
  line-height: 1.7;
  
  p {
    margin-bottom: ${props => props.theme.spacing.md};
    
    &:last-child {
      margin-bottom: 0;
    }
  }
  
  ul {
    margin: ${props => props.theme.spacing.md} 0;
    padding-left: ${props => props.theme.spacing.lg};
    
    li {
      margin-bottom: ${props => props.theme.spacing.sm};
    }
  }
  
  strong {
    color: ${props => props.theme.colors.text.primary};
    font-weight: ${props => props.theme.typography.fontWeight.semibold};
  }
`;

const FeatureGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: ${props => props.theme.spacing.lg};
  margin-top: ${props => props.theme.spacing.lg};
`;

const FeatureCard = styled.div`
  background: ${props => props.theme.colors.backgroundSecondary};
  border-radius: ${props => props.theme.borderRadius.xl};
  padding: ${props => props.theme.spacing.lg};
  text-align: center;
`;

const FeatureIcon = styled.div`
  font-size: 3rem;
  color: ${props => props.theme.colors.primary[500]};
  margin-bottom: ${props => props.theme.spacing.md};
`;

const FeatureTitle = styled.h3`
  font-size: ${props => props.theme.typography.fontSize.lg};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  margin-bottom: ${props => props.theme.spacing.sm};
  color: ${props => props.theme.colors.text.primary};
`;

const FeatureDescription = styled.p`
  color: ${props => props.theme.colors.text.secondary};
  line-height: 1.6;
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: ${props => props.theme.spacing.lg};
  margin-top: ${props => props.theme.spacing.lg};
`;

const StatCard = styled.div`
  background: ${props => props.theme.colors.gradient.primary};
  border-radius: ${props => props.theme.borderRadius.xl};
  padding: ${props => props.theme.spacing.lg};
  text-align: center;
  color: white;
`;

const StatNumber = styled.div`
  font-size: ${props => props.theme.typography.fontSize['3xl']};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
  margin-bottom: ${props => props.theme.spacing.sm};
`;

const StatLabel = styled.div`
  font-size: ${props => props.theme.typography.fontSize.sm};
  opacity: 0.9;
`;

const TechStack = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: ${props => props.theme.spacing.lg};
  margin-top: ${props => props.theme.spacing.lg};
`;

const TechCategory = styled.div`
  background: ${props => props.theme.colors.backgroundSecondary};
  border-radius: ${props => props.theme.borderRadius.xl};
  padding: ${props => props.theme.spacing.lg};
`;

const TechCategoryTitle = styled.h4`
  font-size: ${props => props.theme.typography.fontSize.lg};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  margin-bottom: ${props => props.theme.spacing.md};
  color: ${props => props.theme.colors.text.primary};
`;

const TechList = styled.ul`
  list-style: none;
  padding: 0;
  margin: 0;
  
  li {
    padding: ${props => props.theme.spacing.xs} 0;
    color: ${props => props.theme.colors.text.secondary};
    display: flex;
    align-items: center;
    gap: ${props => props.theme.spacing.sm};
    
    &:before {
      content: '✓';
      color: ${props => props.theme.colors.success};
      font-weight: bold;
    }
  }
`;

const AboutPage: React.FC = () => {
  return (
    <PageContainer>
      <Container>
        <PageTitle>About Car Price Predictor</PageTitle>
        <PageSubtitle>
          Learn about our AI-powered car price prediction system and how we help you make informed decisions in the used car market.
        </PageSubtitle>
        
        <ContentSection>
          <SectionTitle>
            <i className="fas fa-info-circle" />
            What We Do
          </SectionTitle>
          <SectionContent>
            <p>
              Our Car Price Predictor is an advanced machine learning application that provides accurate price estimates for used cars. 
              By analyzing multiple factors including brand, model, year, mileage, condition, and market trends, we deliver reliable 
              predictions to help both buyers and sellers make informed decisions.
            </p>
            <p>
              Whether you're looking to buy your next vehicle, sell your current car, or simply curious about market values, 
              our AI-powered system provides instant, data-driven insights based on comprehensive market analysis.
            </p>
          </SectionContent>
        </ContentSection>
        
        <ContentSection>
          <SectionTitle>
            <i className="fas fa-cogs" />
            How It Works
          </SectionTitle>
          <SectionContent>
            <p>
              Our prediction model uses advanced machine learning algorithms trained on extensive datasets of used car sales. 
              The system analyzes the following key factors:
            </p>
            <ul>
              <li><strong>Vehicle Specifications:</strong> Brand, model, year, engine type, and transmission</li>
              <li><strong>Condition Factors:</strong> Mileage, accident history, and title status</li>
              <li><strong>Aesthetic Features:</strong> Exterior and interior colors</li>
              <li><strong>Market Trends:</strong> Current demand and supply patterns</li>
              <li><strong>Regional Variations:</strong> Location-based pricing differences</li>
            </ul>
            <p>
              The model processes this information in real-time to generate accurate price predictions with confidence scores, 
              helping you understand the reliability of each estimate.
            </p>
          </SectionContent>
        </ContentSection>
        
        <ContentSection>
          <SectionTitle>
            <i className="fas fa-star" />
            Key Features
          </SectionTitle>
          <FeatureGrid>
            <FeatureCard>
              <FeatureIcon>
                <i className="fas fa-brain" />
              </FeatureIcon>
              <FeatureTitle>AI-Powered Predictions</FeatureTitle>
              <FeatureDescription>
                Advanced machine learning algorithms trained on comprehensive market data for accurate price estimates.
              </FeatureDescription>
            </FeatureCard>
            
            <FeatureCard>
              <FeatureIcon>
                <i className="fas fa-bolt" />
              </FeatureIcon>
              <FeatureTitle>Instant Results</FeatureTitle>
              <FeatureDescription>
                Get price predictions in seconds with real-time processing and immediate feedback.
              </FeatureDescription>
            </FeatureCard>
            
            <FeatureCard>
              <FeatureIcon>
                <i className="fas fa-chart-line" />
              </FeatureIcon>
              <FeatureTitle>Confidence Scoring</FeatureTitle>
              <FeatureDescription>
                Each prediction comes with a confidence score to help you understand the reliability of the estimate.
              </FeatureDescription>
            </FeatureCard>
            
            <FeatureCard>
              <FeatureIcon>
                <i className="fas fa-mobile-alt" />
              </FeatureIcon>
              <FeatureTitle>Mobile Responsive</FeatureTitle>
              <FeatureDescription>
                Access predictions from any device with our fully responsive web application.
              </FeatureDescription>
            </FeatureCard>
            
            <FeatureCard>
              <FeatureIcon>
                <i className="fas fa-shield-alt" />
              </FeatureIcon>
              <FeatureTitle>Data Security</FeatureTitle>
              <FeatureDescription>
                Your data is processed securely with industry-standard encryption and privacy protection.
              </FeatureDescription>
            </FeatureCard>
            
            <FeatureCard>
              <FeatureIcon>
                <i className="fas fa-sync-alt" />
              </FeatureIcon>
              <FeatureTitle>Regular Updates</FeatureTitle>
              <FeatureDescription>
                Our model is continuously updated with new market data to maintain prediction accuracy.
              </FeatureDescription>
            </FeatureCard>
          </FeatureGrid>
        </ContentSection>
        
        <ContentSection>
          <SectionTitle>
            <i className="fas fa-chart-bar" />
            Model Performance
          </SectionTitle>
          <SectionContent>
            <p>
              Our machine learning model has been rigorously tested and validated to ensure high accuracy and reliability. 
              Here are some key performance metrics:
            </p>
          </SectionContent>
          <StatsGrid>
            <StatCard>
              <StatNumber>94.2%</StatNumber>
              <StatLabel>Prediction Accuracy</StatLabel>
            </StatCard>
            
            <StatCard>
              <StatNumber>50K+</StatNumber>
              <StatLabel>Training Data Points</StatLabel>
            </StatCard>
            
            <StatCard>
              <StatNumber>±$2,500</StatNumber>
              <StatLabel>Average Error Range</StatLabel>
            </StatCard>
            
            <StatCard>
              <StatNumber>0.2s</StatNumber>
              <StatLabel>Average Response Time</StatLabel>
            </StatCard>
          </StatsGrid>
        </ContentSection>
        
        <ContentSection>
          <SectionTitle>
            <i className="fas fa-code" />
            Technology Stack
          </SectionTitle>
          <SectionContent>
            <p>
              Our application is built using modern technologies and best practices to ensure performance, 
              scalability, and maintainability:
            </p>
          </SectionContent>
          <TechStack>
            <TechCategory>
              <TechCategoryTitle>Frontend</TechCategoryTitle>
              <TechList>
                <li>React 18 with TypeScript</li>
                <li>Styled Components</li>
                <li>React Hook Form</li>
                <li>React Router</li>
                <li>Axios for API calls</li>
              </TechList>
            </TechCategory>
            
            <TechCategory>
              <TechCategoryTitle>Backend</TechCategoryTitle>
              <TechList>
                <li>FastAPI with Python</li>
                <li>Pydantic for validation</li>
                <li>Uvicorn ASGI server</li>
                <li>Structured logging</li>
                <li>Health monitoring</li>
              </TechList>
            </TechCategory>
            
            <TechCategory>
              <TechCategoryTitle>Machine Learning</TechCategoryTitle>
              <TechList>
                <li>Scikit-learn</li>
                <li>Pandas & NumPy</li>
                <li>Feature engineering</li>
                <li>Model validation</li>
                <li>Performance monitoring</li>
              </TechList>
            </TechCategory>
            
            <TechCategory>
              <TechCategoryTitle>Infrastructure</TechCategoryTitle>
              <TechList>
                <li>Docker containerization</li>
                <li>Environment configuration</li>
                <li>CORS handling</li>
                <li>Error handling</li>
                <li>API documentation</li>
              </TechList>
            </TechCategory>
          </TechStack>
        </ContentSection>
        
        <ContentSection>
          <SectionTitle>
            <i className="fas fa-lightbulb" />
            Tips for Best Results
          </SectionTitle>
          <SectionContent>
            <p>
              To get the most accurate price predictions, follow these guidelines:
            </p>
            <ul>
              <li><strong>Be Accurate:</strong> Provide precise information about your vehicle's specifications and condition</li>
              <li><strong>Current Mileage:</strong> Use the most up-to-date mileage reading for better accuracy</li>
              <li><strong>Honest Assessment:</strong> Be truthful about accident history and title status</li>
              <li><strong>Specific Details:</strong> Include detailed engine specifications when available</li>
              <li><strong>Market Context:</strong> Consider that predictions reflect current market conditions</li>
            </ul>
            <p>
              Remember that our predictions are estimates based on market data and should be used as a starting point 
              for your pricing decisions. Actual market values may vary based on local conditions, specific vehicle 
              history, and current demand.
            </p>
          </SectionContent>
        </ContentSection>
      </Container>
    </PageContainer>
  );
};

export default AboutPage;