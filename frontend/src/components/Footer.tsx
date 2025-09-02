import React from 'react';
import styled from 'styled-components';
import { Link } from 'react-router-dom';

const FooterContainer = styled.footer`
  background-color: ${props => props.theme.colors.secondary[900]};
  color: ${props => props.theme.colors.text.inverse};
  padding: ${props => props.theme.spacing.xl} 0 ${props => props.theme.spacing.lg};
  margin-top: auto;
`;

const FooterContent = styled.div`
  max-width: ${props => props.theme.spacing.container};
  margin: 0 auto;
  padding: 0 ${props => props.theme.spacing.lg};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    padding: 0 ${props => props.theme.spacing.md};
  }
`;

const FooterGrid = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: ${props => props.theme.spacing.xl};
  margin-bottom: ${props => props.theme.spacing.xl};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    flex-direction: column;
    gap: ${props => props.theme.spacing.lg};
  }
`;

const FooterSection = styled.div`
  flex: 1;
  
  h3 {
    font-size: ${props => props.theme.typography.fontSize.lg};
    font-weight: ${props => props.theme.typography.fontWeight.semibold};
    margin-bottom: ${props => props.theme.spacing.md};
    color: ${props => props.theme.colors.text.inverse};
  }
  
  p {
    color: ${props => props.theme.colors.secondary[300]};
    line-height: ${props => props.theme.typography.lineHeight.relaxed};
    margin-bottom: ${props => props.theme.spacing.sm};
  }
  
  &:last-child {
    flex: 0 0 auto;
    min-width: 200px;
    margin-left: ${props => props.theme.spacing.xl};
    
    @media (max-width: ${props => props.theme.breakpoints.md}) {
      margin-left: 0;
      margin-top: ${props => props.theme.spacing.lg};
    }
  }
`;

const FooterLinks = styled.ul`
  list-style: none;
  padding: 0;
  margin: 0;
  
  li {
    margin-bottom: ${props => props.theme.spacing.sm};
  }
`;

const FooterLink = styled(Link)`
  color: ${props => props.theme.colors.secondary[300]};
  text-decoration: none;
  transition: color ${props => props.theme.transitions.fast};
  
  &:hover {
    color: ${props => props.theme.colors.text.inverse};
  }
`;

const ExternalLink = styled.a`
  color: ${props => props.theme.colors.secondary[300]};
  text-decoration: none;
  transition: color ${props => props.theme.transitions.fast};
  
  &:hover {
    color: ${props => props.theme.colors.text.inverse};
  }
`;

const SocialLinks = styled.div`
  display: flex;
  gap: ${props => props.theme.spacing.md};
  margin-top: ${props => props.theme.spacing.md};
`;

const SocialLink = styled.a`
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  background-color: ${props => props.theme.colors.secondary[800]};
  color: ${props => props.theme.colors.secondary[300]};
  border-radius: ${props => props.theme.borderRadius.lg};
  text-decoration: none;
  transition: all ${props => props.theme.transitions.fast};
  
  &:hover {
    background-color: ${props => props.theme.colors.primary[600]};
    color: ${props => props.theme.colors.text.inverse};
    transform: translateY(-2px);
  }
  
  i {
    font-size: 1.2rem;
  }
`;

const FooterBottom = styled.div`
  border-top: 1px solid ${props => props.theme.colors.secondary[800]};
  padding-top: ${props => props.theme.spacing.lg};
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: ${props => props.theme.spacing.md};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    flex-direction: column;
    text-align: center;
  }
`;

const Copyright = styled.p`
  color: ${props => props.theme.colors.secondary[400]};
  font-size: ${props => props.theme.typography.fontSize.sm};
  margin: 0;
`;

const TechStack = styled.div`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  color: ${props => props.theme.colors.secondary[400]};
  font-size: ${props => props.theme.typography.fontSize.sm};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    flex-wrap: wrap;
    justify-content: center;
  }
`;

const TechBadge = styled.span`
  background-color: ${props => props.theme.colors.secondary[800]};
  color: ${props => props.theme.colors.secondary[300]};
  padding: ${props => props.theme.spacing.xs} ${props => props.theme.spacing.sm};
  border-radius: ${props => props.theme.borderRadius.base};
  font-size: ${props => props.theme.typography.fontSize.xs};
  font-weight: ${props => props.theme.typography.fontWeight.medium};
`;

const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();
  
  return (
    <FooterContainer>
      <FooterContent>
        <FooterGrid>
          <FooterSection>
            <h3>
              <i className="fas fa-car" style={{ marginRight: '8px' }} />
              CarPredictor
            </h3>
            <p>
              AI-powered used car price prediction using advanced machine learning algorithms. 
              Get accurate price estimates for your vehicle in seconds.
            </p>
            <p>
              Built with modern web technologies and trained on comprehensive automotive data 
              to provide reliable market valuations.
            </p>
            <SocialLinks>
              <SocialLink href="https://github.com/yassinSedki?tab=overview&from=2025-06-01&to=2025-06-30" target="_blank" rel="noopener noreferrer">
                <i className="fab fa-github" />
              </SocialLink>
              <SocialLink href="https://www.linkedin.com/in/yassin-sedki-a2657b252/" target="_blank" rel="noopener noreferrer">
                <i className="fab fa-linkedin" />
              </SocialLink>
            </SocialLinks>
          </FooterSection>
          
          <FooterSection>
            <h3>Quick Links</h3>
            <FooterLinks>
              <li><FooterLink to="/">Home</FooterLink></li>
              <li><FooterLink to="/predict">Price Prediction</FooterLink></li>
              <li><FooterLink to="/about">About Us</FooterLink></li>
            </FooterLinks>
          </FooterSection>
        </FooterGrid>
        
        <FooterBottom>
          <Copyright>
            © {currentYear} CarPredictor. All rights reserved. 
            Yassin Sedki.
          </Copyright>
          
          <TechStack>
            <span>Powered by:</span>
            <TechBadge>React</TechBadge>
            <TechBadge>TypeScript</TechBadge>
            <TechBadge>FastAPI</TechBadge>
            <TechBadge>Python</TechBadge>
            <TechBadge>ML</TechBadge>
          </TechStack>
        </FooterBottom>
      </FooterContent>
    </FooterContainer>
  );
};

export default Footer;