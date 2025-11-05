"""Context builder for generating comprehensive context packages."""

from typing import Optional, Dict, Any, List
from ai.gemini_client import GeminiClient, get_gemini_client
from models.prompt import AnalysisResult, ContextPackage
from models.project import Constraint, TechStack
from config.constants import ConstraintType


class ContextBuilder:
    """Builder for creating comprehensive context packages.
    
    Coordinates with Gemini AI to build system context, project context,
    and identify constraints for prompt generation.
    """
    
    def __init__(self, client: Optional[GeminiClient] = None) -> None:
        """Initialize context builder.
        
        Args:
            client: Gemini client instance. If None, uses global client.
        """
        self.client = client or get_gemini_client()
    
    async def build_context(self, analysis: AnalysisResult) -> ContextPackage:
        """Build complete context package from analysis result.
        
        This is the main coordination method that orchestrates all sub-agents
        to build a comprehensive context package.
        
        Args:
            analysis: Analysis result from ObjectiveAnalyzer
            
        Returns:
            Complete ContextPackage with all contexts and constraints
            
        Raises:
            ValueError: If analysis is invalid
        """
        if not analysis:
            raise ValueError("Analysis result is required")
        
        # Coordinate agents to build different context components
        system_context = await self.build_system_context(analysis)
        project_context = await self.build_project_context(analysis)
        constraints = await self.identify_constraints(analysis)
        
        # Build metadata
        metadata = {
            'confidence_score': analysis.confidence_score,
            'project_type': analysis.project_type,
            'needs_clarification': analysis.needs_clarification
        }
        
        return ContextPackage(
            system_context=system_context,
            project_context=project_context,
            constraints=[c.model_dump() for c in constraints],
            metadata=metadata
        )
    
    async def build_system_context(self, analysis: AnalysisResult) -> Dict[str, Any]:
        """Build system-level context information.
        
        Generates context about the technical environment, architecture patterns,
        development setup, and system-level considerations.
        
        Args:
            analysis: Analysis result containing suggested technologies
            
        Returns:
            Dictionary containing system context information
        """
        suggested_tech = analysis.suggested_tech
        language = suggested_tech.get('language', 'Python')
        framework = suggested_tech.get('framework', '')
        database = suggested_tech.get('database', '')
        additional_tools = suggested_tech.get('additional_tools', [])
        
        prompt = f"""
        Generate comprehensive system-level context for a project with these technologies:
        - Language: {language}
        - Framework: {framework or 'None specified'}
        - Database: {database or 'None specified'}
        - Additional Tools: {', '.join(additional_tools) if additional_tools else 'None'}
        
        Provide detailed context including:
        1. programming_language: The primary language with version recommendations
        2. framework: Framework details and best practices
        3. architecture_pattern: Recommended architecture (e.g., MVC, microservices, layered)
        4. development_environment: Development setup and tools
        5. database: Database system and configuration
        6. best_practices: List of best practices to follow
        7. folder_structure: Recommended project folder structure
        8. testing_strategy: Testing approach and frameworks
        
        Return as JSON with these keys.
        """
        
        try:
            system_context = await self.client.generate_structured(
                prompt,
                temperature=0.4
            )
            
            # Ensure all required keys exist
            return {
                'programming_language': system_context.get('programming_language', language),
                'framework': system_context.get('framework', framework),
                'database': system_context.get('database', database),
                'architecture_pattern': system_context.get('architecture_pattern', 'Layered Architecture'),
                'development_environment': system_context.get('development_environment', 'Standard IDE'),
                'best_practices': system_context.get('best_practices', ['Follow coding standards', 'Write tests']),
                'folder_structure': system_context.get('folder_structure', 'Standard project structure'),
                'testing_strategy': system_context.get('testing_strategy', 'Unit and integration testing')
            }
        
        except Exception:
            # Fallback to basic system context
            return self._get_default_system_context(language, framework, database)
    
    async def build_project_context(self, analysis: AnalysisResult) -> Dict[str, Any]:
        """Build project-specific context information.
        
        Generates context about project scope, features, data models,
        user roles, and project-specific considerations.
        
        Args:
            analysis: Analysis result containing project details
            
        Returns:
            Dictionary containing project context information
        """
        prompt = f"""
        Generate comprehensive project-specific context for this project:
        
        Project Type: {analysis.project_type}
        Target Audience: {analysis.target_audience}
        Key Features: {', '.join(analysis.features)}
        
        Provide detailed context including:
        1. project_type: The type of project
        2. target_audience: Who will use this project
        3. features: List of key features
        4. scope: Clear project scope definition (2-3 sentences)
        5. objectives: Main project objectives
        6. data_models: List of main data models/entities needed
        7. user_roles: Different user roles and their permissions
        8. core_workflows: Key user workflows and interactions
        9. integration_points: External systems or APIs to integrate
        
        Return as JSON with these keys.
        """
        
        try:
            project_context = await self.client.generate_structured(
                prompt,
                temperature=0.4
            )
            
            # Ensure all required keys exist
            return {
                'project_type': project_context.get('project_type', analysis.project_type),
                'target_audience': project_context.get('target_audience', analysis.target_audience),
                'features': project_context.get('features', analysis.features),
                'scope': project_context.get('scope', f'A {analysis.project_type} project'),
                'objectives': project_context.get('objectives', []),
                'data_models': project_context.get('data_models', []),
                'user_roles': project_context.get('user_roles', ['User', 'Admin']),
                'core_workflows': project_context.get('core_workflows', []),
                'integration_points': project_context.get('integration_points', [])
            }
        
        except Exception:
            # Fallback to basic project context
            return self._get_default_project_context(analysis)
    
    async def identify_constraints(self, analysis: AnalysisResult) -> List[Constraint]:
        """Identify technical and business constraints for the project.
        
        Analyzes the project to identify constraints related to performance,
        security, technical limitations, and business requirements.
        
        Args:
            analysis: Analysis result containing project details
            
        Returns:
            List of identified Constraint objects
        """
        prompt = f"""
        Identify key constraints for this project:
        
        Project Type: {analysis.project_type}
        Target Audience: {analysis.target_audience}
        Features: {', '.join(analysis.features)}
        Technologies: {analysis.suggested_tech.get('language', 'Not specified')}
        
        Identify 3-6 important constraints across these categories:
        - TECHNICAL: Technology limitations, compatibility requirements
        - BUSINESS: Budget, timeline, resource constraints
        - PERFORMANCE: Speed, scalability, resource usage requirements
        - SECURITY: Security and privacy requirements
        
        For each constraint provide:
        - type: One of (technical, business, performance, security)
        - description: Clear description of the constraint
        - impact: How this affects the project implementation
        
        Return as JSON array of constraint objects.
        Example: [
            {{
                "type": "performance",
                "description": "API response time must be under 200ms",
                "impact": "Requires caching strategy and optimized queries"
            }}
        ]
        """
        
        try:
            constraints_data = await self.client.generate_structured(
                prompt,
                temperature=0.4
            )
            
            # Parse constraints
            constraints = []
            constraint_list = constraints_data if isinstance(constraints_data, list) else constraints_data.get('constraints', [])
            
            for c_data in constraint_list:
                try:
                    # Map string type to ConstraintType enum
                    constraint_type_str = c_data.get('type', 'technical').lower()
                    constraint_type = self._parse_constraint_type(constraint_type_str)
                    
                    constraint = Constraint(
                        type=constraint_type,
                        description=c_data.get('description', 'Constraint description'),
                        impact=c_data.get('impact', 'Impact on project')
                    )
                    constraints.append(constraint)
                except Exception:
                    # Skip invalid constraints
                    continue
            
            # If no constraints were parsed, add defaults
            if not constraints:
                constraints = self._get_default_constraints(analysis.project_type)
            
            return constraints
        
        except Exception:
            # Fallback to default constraints
            return self._get_default_constraints(analysis.project_type)
    
    def coordinate_agents(self) -> None:
        """Coordinate multiple sub-agents for context building.
        
        This method sets up coordination between different specialized agents
        that work together to build comprehensive context. In this implementation,
        we use a single Gemini client with different prompts, but this could be
        extended to use Agent Lightning for more sophisticated coordination.
        
        Note: This is a placeholder for future Agent Lightning integration.
        Currently, coordination is handled through the build_context method.
        """
        # Placeholder for Agent Lightning coordination
        # In a full implementation, this would:
        # 1. Initialize multiple specialized agents
        # 2. Set up communication channels
        # 3. Define agent workflows
        # 4. Implement agent coordination logic
        pass
    
    def _get_default_system_context(
        self,
        language: str,
        framework: str,
        database: str
    ) -> Dict[str, Any]:
        """Get default system context when AI generation fails.
        
        Args:
            language: Programming language
            framework: Framework name
            database: Database system
            
        Returns:
            Default system context dictionary
        """
        return {
            'programming_language': f'{language} (latest stable version)',
            'framework': framework or 'Standard framework',
            'database': database or 'Standard database',
            'architecture_pattern': 'Layered Architecture with separation of concerns',
            'development_environment': f'{language} development environment with IDE',
            'best_practices': [f'Follow {language} conventions', 'Write tests', 'Document code'],
            'folder_structure': 'Standard project structure with src/, tests/, docs/',
            'testing_strategy': 'Unit and integration testing with appropriate framework'
        }
    
    def _get_default_project_context(self, analysis: AnalysisResult) -> Dict[str, Any]:
        """Get default project context when AI generation fails.
        
        Args:
            analysis: Analysis result
            
        Returns:
            Default project context dictionary
        """
        return {
            'project_type': analysis.project_type,
            'target_audience': analysis.target_audience,
            'features': analysis.features,
            'scope': f'A {analysis.project_type.replace("_", " ")} targeting {analysis.target_audience}',
            'objectives': ['Deliver core functionality', 'Ensure good user experience'],
            'data_models': ['User', 'Session', 'Data'],
            'user_roles': ['User', 'Admin'],
            'core_workflows': ['User registration', 'Authentication', 'Main functionality'],
            'integration_points': ['External APIs as needed']
        }
    
    def _get_default_constraints(self, project_type: str) -> List[Constraint]:
        """Get default constraints based on project type.
        
        Args:
            project_type: Type of project
            
        Returns:
            List of default constraints
        """
        constraints = [
            Constraint(
                type=ConstraintType.PERFORMANCE,
                description='Application should respond within 2 seconds for typical operations',
                impact='Requires efficient algorithms and database query optimization'
            ),
            Constraint(
                type=ConstraintType.SECURITY,
                description='User data must be encrypted and securely stored',
                impact='Implement encryption, secure authentication, and follow security best practices'
            ),
            Constraint(
                type=ConstraintType.TECHNICAL,
                description='Code must be maintainable and follow established patterns',
                impact='Use clear architecture, documentation, and coding standards'
            )
        ]
        
        # Add project-type specific constraints
        if 'web' in project_type:
            constraints.append(
                Constraint(
                    type=ConstraintType.PERFORMANCE,
                    description='Web pages should load within 3 seconds',
                    impact='Optimize assets, implement caching, and use CDN'
                )
            )
        elif 'mobile' in project_type:
            constraints.append(
                Constraint(
                    type=ConstraintType.TECHNICAL,
                    description='Application must work offline with data synchronization',
                    impact='Implement local storage and sync mechanisms'
                )
            )
        elif 'api' in project_type:
            constraints.append(
                Constraint(
                    type=ConstraintType.PERFORMANCE,
                    description='API endpoints must handle 1000 requests per second',
                    impact='Implement rate limiting, caching, and horizontal scaling'
                )
            )
        
        return constraints
    
    def _parse_constraint_type(self, type_str: str) -> ConstraintType:
        """Parse constraint type string to ConstraintType enum.
        
        Args:
            type_str: Constraint type as string
            
        Returns:
            ConstraintType enum value
        """
        type_mapping = {
            'technical': ConstraintType.TECHNICAL,
            'business': ConstraintType.BUSINESS,
            'performance': ConstraintType.PERFORMANCE,
            'security': ConstraintType.SECURITY
        }
        
        return type_mapping.get(type_str.lower(), ConstraintType.TECHNICAL)
