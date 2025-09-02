import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import styled from 'styled-components';

const HeaderContainer = styled.header`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: ${props => props.theme.spacing.header};
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid ${props => props.theme.colors.border.light};
  z-index: ${props => props.theme.zIndex.fixed};
  transition: all ${props => props.theme.transitions.normal};
`;

const Nav = styled.nav`
  max-width: ${props => props.theme.spacing.container};
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 ${props => props.theme.spacing.lg};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    padding: 0 ${props => props.theme.spacing.md};
  }
`;

const Logo = styled(Link)`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  font-size: ${props => props.theme.typography.fontSize.xl};
  font-weight: ${props => props.theme.typography.fontWeight.bold};
  color: ${props => props.theme.colors.primary[600]};
  text-decoration: none;
  transition: color ${props => props.theme.transitions.fast};
  
  &:hover {
    color: ${props => props.theme.colors.primary[700]};
  }
  
  i {
    font-size: 1.5rem;
  }
`;

const NavLinks = styled.div<{ isOpen: boolean }>`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.lg};
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    position: fixed;
    top: ${props => props.theme.spacing.header};
    left: 0;
    right: 0;
    background: white;
    flex-direction: column;
    padding: ${props => props.theme.spacing.lg};
    border-bottom: 1px solid ${props => props.theme.colors.border.light};
    transform: translateY(${props => props.isOpen ? '0' : '-100%'});
    opacity: ${props => props.isOpen ? '1' : '0'};
    visibility: ${props => props.isOpen ? 'visible' : 'hidden'};
    transition: all ${props => props.theme.transitions.normal};
    gap: ${props => props.theme.spacing.md};
  }
`;

const NavLink = styled(Link)<{ isActive: boolean }>`
  color: ${props => props.isActive 
    ? props.theme.colors.primary[600] 
    : props.theme.colors.text.secondary};
  font-weight: ${props => props.isActive 
    ? props.theme.typography.fontWeight.semibold 
    : props.theme.typography.fontWeight.normal};
  text-decoration: none;
  padding: ${props => props.theme.spacing.sm} ${props => props.theme.spacing.md};
  border-radius: ${props => props.theme.borderRadius.md};
  transition: all ${props => props.theme.transitions.fast};
  position: relative;
  
  &:hover {
    color: ${props => props.theme.colors.primary[600]};
    background-color: ${props => props.theme.colors.primary[50]};
  }
  
  &::after {
    content: '';
    position: absolute;
    bottom: -2px;
    left: 50%;
    transform: translateX(-50%);
    width: ${props => props.isActive ? '100%' : '0'};
    height: 2px;
    background-color: ${props => props.theme.colors.primary[600]};
    transition: width ${props => props.theme.transitions.fast};
  }
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    width: 100%;
    text-align: center;
    padding: ${props => props.theme.spacing.md};
    
    &::after {
      display: none;
    }
  }
`;

const PredictButton = styled(Link)`
  background: ${props => props.theme.colors.gradient.primary};
  color: white;
  padding: ${props => props.theme.components.button.sizes.md.padding};
  border-radius: ${props => props.theme.components.button.sizes.md.borderRadius};
  font-weight: ${props => props.theme.typography.fontWeight.semibold};
  text-decoration: none;
  transition: all ${props => props.theme.transitions.fast};
  box-shadow: ${props => props.theme.shadows.sm};
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: ${props => props.theme.shadows.md};
  }
  
  &:active {
    transform: translateY(0);
  }
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    width: 100%;
    text-align: center;
    margin-top: ${props => props.theme.spacing.md};
  }
`;

const MobileMenuButton = styled.button`
  display: none;
  background: none;
  border: none;
  font-size: 1.5rem;
  color: ${props => props.theme.colors.text.primary};
  cursor: pointer;
  padding: ${props => props.theme.spacing.sm};
  border-radius: ${props => props.theme.borderRadius.md};
  transition: all ${props => props.theme.transitions.fast};
  
  &:hover {
    background-color: ${props => props.theme.colors.backgroundSecondary};
  }
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    display: block;
  }
`;

const StatusIndicator = styled.div<{ status: 'online' | 'offline' | 'loading' }>`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.xs};
  font-size: ${props => props.theme.typography.fontSize.sm};
  color: ${props => {
    switch (props.status) {
      case 'online': return props.theme.colors.success;
      case 'offline': return props.theme.colors.error;
      case 'loading': return props.theme.colors.warning;
      default: return props.theme.colors.text.secondary;
    }
  }};
  
  &::before {
    content: '';
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background-color: currentColor;
    animation: ${props => props.status === 'loading' ? 'pulse 2s infinite' : 'none'};
  }
  
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }
  
  @media (max-width: ${props => props.theme.breakpoints.md}) {
    display: none;
  }
`;

interface HeaderProps {
  apiStatus?: 'online' | 'offline' | 'loading';
}

const Header: React.FC<HeaderProps> = ({ apiStatus = 'loading' }) => {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const location = useLocation();
  
  const toggleMobileMenu = () => {
    setIsMobileMenuOpen(!isMobileMenuOpen);
  };
  
  const closeMobileMenu = () => {
    setIsMobileMenuOpen(false);
  };
  
  const isActive = (path: string) => {
    return location.pathname === path;
  };
  
  const getStatusText = () => {
    switch (apiStatus) {
      case 'online': return 'API Online';
      case 'offline': return 'API Offline';
      case 'loading': return 'Connecting...';
      default: return 'Unknown';
    }
  };
  
  return (
    <HeaderContainer>
      <Nav>
        <Logo to="/" onClick={closeMobileMenu}>
          <i className="fas fa-car" />
          CarPredictor
        </Logo>
        
        <NavLinks isOpen={isMobileMenuOpen}>
          <NavLink 
            to="/" 
            isActive={isActive('/')}
            onClick={closeMobileMenu}
          >
            Home
          </NavLink>
          <NavLink 
            to="/predict" 
            isActive={isActive('/predict')}
            onClick={closeMobileMenu}
          >
            Predict Price
          </NavLink>
          <NavLink 
            to="/about" 
            isActive={isActive('/about')}
            onClick={closeMobileMenu}
          >
            About
          </NavLink>
          
          {/* <StatusIndicator status={apiStatus}>
            {getStatusText()}
          </StatusIndicator> */}
          
          <PredictButton to="/predict" onClick={closeMobileMenu}>
            <i className="fas fa-calculator" style={{ marginRight: '8px' }} />
            Get Price Estimate
          </PredictButton>
        </NavLinks>
        
        <MobileMenuButton onClick={toggleMobileMenu}>
          <i className={`fas ${isMobileMenuOpen ? 'fa-times' : 'fa-bars'}`} />
        </MobileMenuButton>
      </Nav>
    </HeaderContainer>
  );
};

export default Header;