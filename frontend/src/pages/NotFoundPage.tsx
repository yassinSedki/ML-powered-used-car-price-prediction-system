import React from 'react';
import { Link } from 'react-router-dom';
import styled from 'styled-components';

const PageContainer = styled.div`
  min-height: calc(100vh - ${props => props.theme.spacing.header});
  display: flex;
  align-items: center;
  justify-content: center;
  padding: ${props => props.theme.spacing['2xl']} 0;
  background: ${props => props.theme.colors.backgroundSecondary};
`;

const Container = styled.div`
  max-width: 600px;
  margin: 0 auto;
  padding: 0 ${props => props.theme.spacing.lg};
  text-align: center;
`;

const ErrorCode = styled.div`
  font-size: 8rem;
  font-weight: ${props => props.theme.typography.fontWeight.bold};
  color: ${props => props.theme.colors.primary[500]};
  margin-bottom: ${props => props.theme.spacing.lg};
  line-height: 1;
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    font-size: 6rem;
  }
  
  @media (max-width: ${props => props.theme.breakpoints.sm}) {
    font-size: 4rem;
  }
`;

const ErrorTitle = styled.h1`
  font-size: ${props => props.theme.typography.fontSize['3xl']};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
  color: ${props => props.theme.colors.text.primary};
  margin-bottom: ${props => props.theme.spacing.md};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    font-size: ${props => props.theme.typography.fontSize['2xl']};
  }
`;

const ErrorDescription = styled.p`
  font-size: ${props => props.theme.typography.fontSize.lg};
  color: ${props => props.theme.colors.text.secondary};
  margin-bottom: ${props => props.theme.spacing['2xl']};
  line-height: 1.6;
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    font-size: ${props => props.theme.typography.fontSize.base};
  }
`;

const ActionButtons = styled.div`
  display: flex;
  gap: ${props => props.theme.spacing.md};
  justify-content: center;
  flex-wrap: wrap;
  margin-bottom: ${props => props.theme.spacing['2xl']};
`;

const PrimaryButton = styled(Link)`
  display: inline-flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  background: ${props => props.theme.colors.gradient.primary};
  color: white;
  padding: ${props => props.theme.components.button.sizes.lg.padding};
  border-radius: ${props => props.theme.components.button.sizes.lg.borderRadius};
  font-size: ${props => props.theme.components.button.sizes.lg.fontSize};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  text-decoration: none;
  transition: all ${props => props.theme.transitions.normal};
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: ${props => props.theme.shadows.lg};
  }
  
  &:active {
    transform: translateY(0);
  }
`;

const SecondaryButton = styled(Link)`
  display: inline-flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  background: white;
  color: ${props => props.theme.colors.primary[600]};
  padding: ${props => props.theme.components.button.sizes.lg.padding};
  border: 2px solid ${props => props.theme.colors.primary[200]};
  border-radius: ${props => props.theme.components.button.sizes.lg.borderRadius};
  font-size: ${props => props.theme.components.button.sizes.lg.fontSize};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  text-decoration: none;
  transition: all ${props => props.theme.transitions.normal};
  
  &:hover {
    background: ${props => props.theme.colors.primary[50]};
    border-color: ${props => props.theme.colors.primary[300]};
    transform: translateY(-2px);
    box-shadow: ${props => props.theme.shadows.lg};
  }
  
  &:active {
    transform: translateY(0);
  }
`;

const IllustrationContainer = styled.div`
  margin-bottom: ${props => props.theme.spacing['2xl']};
  opacity: 0.6;
`;

const CarIllustration = styled.div`
  font-size: 6rem;
  color: ${props => props.theme.colors.secondary[400]};
  margin-bottom: ${props => props.theme.spacing.lg};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    font-size: 4rem;
  }
`;

const HelpfulLinks = styled.div`
  background: white;
  border-radius: ${props => props.theme.borderRadius.xl};
  padding: ${props => props.theme.spacing.lg};
  box-shadow: ${props => props.theme.shadows.md};
`;

const HelpfulLinksTitle = styled.h3`
  font-size: ${props => props.theme.typography.fontSize.lg};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  color: ${props => props.theme.colors.text.primary};
  margin-bottom: ${props => props.theme.spacing.md};
`;

const LinksList = styled.ul`
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: ${props => props.theme.spacing.sm};
`;

const LinkItem = styled.li`
  a {
    display: flex;
    align-items: center;
    gap: ${props => props.theme.spacing.sm};
    color: ${props => props.theme.colors.primary[600]};
    text-decoration: none;
    padding: ${props => props.theme.spacing.sm};
    border-radius: ${props => props.theme.borderRadius.md};
    transition: all ${props => props.theme.transitions.fast};
    
    &:hover {
      background: ${props => props.theme.colors.primary[50]};
      color: ${props => props.theme.colors.primary[700]};
    }
    
    i {
      width: 20px;
      text-align: center;
    }
  }
`;

const NotFoundPage: React.FC = () => {
  return (
    <PageContainer>
      <Container>
        <IllustrationContainer>
          <CarIllustration>
            <i className="fas fa-car-crash" />
          </CarIllustration>
        </IllustrationContainer>
        
        <ErrorCode>404</ErrorCode>
        
        <ErrorTitle>Oops! Page Not Found</ErrorTitle>
        
        <ErrorDescription>
          The page you're looking for seems to have taken a wrong turn. 
          Don't worry, even the best GPS systems make mistakes sometimes!
        </ErrorDescription>
        
        <ActionButtons>
          <PrimaryButton to="/">
            <i className="fas fa-home" />
            Go Home
          </PrimaryButton>
          
          <SecondaryButton to="/predict">
            <i className="fas fa-calculator" />
            Try Prediction
          </SecondaryButton>
        </ActionButtons>
        
        <HelpfulLinks>
          <HelpfulLinksTitle>Maybe you were looking for:</HelpfulLinksTitle>
          <LinksList>
            <LinkItem>
              <Link to="/">
                <i className="fas fa-home" />
                Home Page - Learn about our car price prediction service
              </Link>
            </LinkItem>
            
            <LinkItem>
              <Link to="/predict">
                <i className="fas fa-calculator" />
                Price Prediction - Get an estimate for your car's value
              </Link>
            </LinkItem>
            
            <LinkItem>
              <Link to="/about">
                <i className="fas fa-info-circle" />
                About Us - Learn how our AI model works
              </Link>
            </LinkItem>
          </LinksList>
        </HelpfulLinks>
      </Container>
    </PageContainer>
  );
};

export default NotFoundPage;