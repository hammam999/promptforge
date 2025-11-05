"""Objective analyzer for project idea analysis."""

from typing import Optional, List, Dict, Any
from ai.gemini_client import GeminiClient, get_gemini_client
from models.prompt import AnalysisResult
from models.project import TechStack, Feature
from config.constants import ProjectType, Priority, Complexity


class ObjectiveAnalyzer:
    """Analyzer for project ideas and objectives.
    
    Uses Gemini AI to analyze project ideas and extract:
    - Project type
    - Key features
    - Target audience
    - Suggested technologies
    - Clarifying questions (if needed)
    """
    
    def __init__(self, client: Optional[GeminiClient] = None) -> None:
        """Initialize objective analyzer.
        
        Args:
            client: Gemini client instance. If None, uses global client.
        """
        self.client = client or get_gemini_client()
    
    async def analyze(self, project_idea: str) -> AnalysisResult:
        """Analyze a project idea comprehensively.
        
        Args:
            project_idea: The project idea text to analyze
            
        Returns:
            AnalysisResult with complete analysis
            
        Raises:
            ValueError: If project idea is empty
        """
        if not project_idea or not project_idea.strip():
            raise ValueError("Project idea cannot be empty")
        
        # Build analysis prompt
        prompt = self._build_analysis_prompt(project_idea)
        
        # Get structured analysis from Gemini
        try:
            analysis_data = await self.client.generate_structured(
                prompt,
                temperature=0.3  # Lower temperature for more consistent analysis
            )
            
            # Parse and validate the response
            return self._parse_analysis_response(analysis_data, project_idea)
        
        except Exception as e:
            # If structured generation fails, fall back to text analysis
            return await self._fallback_analysis(project_idea)
    
    async def extract_project_type(self, project_idea: str) -> str:
        """Extract and determine the project type.
        
        Args:
            project_idea: The project idea text
            
        Returns:
            Project type string (e.g., "web_application", "mobile_application")
        """
        prompt = f"""
        Analyze this project idea and determine its type: "{project_idea}"
        
        Choose ONE of these types:
        - web_application
        - desktop_application
        - mobile_application
        - api_service
        - cli_tool
        - library
        - data_pipeline
        
        Respond with ONLY the type name, nothing else.
        """
        
        response = await self.client.generate_text(prompt, temperature=0.2)
        project_type = response.strip().lower()
        
        # Validate against known types
        valid_types = [pt.value for pt in ProjectType]
        if project_type in valid_types:
            return project_type
        
        # Default to web_application if unclear
        return "web_application"
    
    async def identify_features(self, project_idea: str) -> List[str]:
        """Identify key features from the project idea.
        
        Args:
            project_idea: The project idea text
            
        Returns:
            List of identified feature descriptions
        """
        prompt = f"""
        Analyze this project idea and list the key features: "{project_idea}"
        
        Provide a list of 3-7 main features.
        Each feature should be a clear, concise description (5-15 words).
        
        Return as JSON array of strings.
        Example: ["User authentication", "Product catalog", "Shopping cart"]
        """
        
        try:
            response = await self.client.generate_structured(prompt, temperature=0.4)
            
            # Handle different response formats
            if isinstance(response, list):
                return [str(f) for f in response if f]
            elif isinstance(response, dict) and 'features' in response:
                return response['features']
            else:
                return []
        
        except Exception:
            # Fallback: extract from text response
            text_response = await self.client.generate_text(prompt, temperature=0.4)
            # Simple extraction: split by newlines and clean
            features = []
            for line in text_response.split('\n'):
                line = line.strip()
                # Remove bullets, numbers, etc.
                line = line.lstrip('•-*0123456789. ')
                if line and len(line) > 10:
                    features.append(line)
            return features[:7]  # Limit to 7 features
    
    async def suggest_technologies(self, project_idea: str, project_type: str) -> Dict[str, Any]:
        """Suggest appropriate technologies for the project.
        
        Args:
            project_idea: The project idea text
            project_type: The determined project type
            
        Returns:
            Dictionary with suggested technologies
        """
        prompt = f"""
        Suggest appropriate technologies for this {project_type} project: "{project_idea}"
        
        Provide suggestions for:
        - language: Primary programming language
        - framework: Main framework (if applicable)
        - database: Database system (if applicable)
        - additional_tools: List of 2-4 additional tools/libraries
        - justification: Brief explanation (1-2 sentences) for the choices
        
        Return as JSON with these exact keys.
        """
        
        try:
            tech_data = await self.client.generate_structured(prompt, temperature=0.4)
            
            # Ensure all required keys exist
            return {
                'language': tech_data.get('language', 'Python'),
                'framework': tech_data.get('framework'),
                'database': tech_data.get('database'),
                'additional_tools': tech_data.get('additional_tools', []),
                'justification': tech_data.get('justification', '')
            }
        
        except Exception:
            # Fallback to sensible defaults based on project type
            return self._get_default_tech_stack(project_type)
    
    async def generate_clarifying_questions(
        self,
        project_idea: str,
        min_confidence: float = 0.7
    ) -> List[str]:
        """Generate clarifying questions for ambiguous project ideas.
        
        Args:
            project_idea: The project idea text
            min_confidence: Minimum confidence threshold (0.0-1.0)
            
        Returns:
            List of clarifying questions (empty if idea is clear)
        """
        prompt = f"""
        Analyze this project idea: "{project_idea}"
        
        Determine if the idea is clear and complete, or if it needs clarification.
        
        If the idea is vague or missing important details, generate 2-4 clarifying questions.
        If the idea is clear, return an empty list.
        
        Return as JSON:
        {{
            "is_clear": true/false,
            "confidence": 0.0-1.0,
            "questions": ["question 1", "question 2", ...]
        }}
        """
        
        try:
            response = await self.client.generate_structured(prompt, temperature=0.3)
            
            is_clear = response.get('is_clear', True)
            confidence = float(response.get('confidence', 1.0))
            questions = response.get('questions', [])
            
            # Return questions if confidence is below threshold
            if not is_clear or confidence < min_confidence:
                return questions
            
            return []
        
        except Exception:
            # If analysis fails, assume idea is clear
            return []
    
    def _build_analysis_prompt(self, project_idea: str) -> str:
        """Build comprehensive analysis prompt.
        
        Args:
            project_idea: The project idea text
            
        Returns:
            Formatted prompt for Gemini
        """
        return f"""
        Analyze this project idea comprehensively: "{project_idea}"
        
        Provide a complete analysis with:
        
        1. project_type: One of (web_application, desktop_application, mobile_application, 
           api_service, cli_tool, library, data_pipeline)
        
        2. features: List of 3-7 key features (strings)
        
        3. target_audience: Who will use this? (string, 1-2 sentences)
        
        4. suggested_tech: Object with:
           - language: Primary programming language
           - framework: Main framework (optional)
           - database: Database system (optional)
           - additional_tools: List of 2-4 tools
           - justification: Why these choices? (1-2 sentences)
        
        5. confidence_score: How clear is the idea? (0.0-1.0)
        
        6. needs_clarification: Does it need more details? (boolean)
        
        7. clarifying_questions: If needs_clarification is true, provide 2-4 questions (list)
        
        Return as valid JSON with these exact keys.
        """
    
    def _parse_analysis_response(
        self,
        analysis_data: Dict[str, Any],
        project_idea: str
    ) -> AnalysisResult:
        """Parse and validate analysis response from Gemini.
        
        Args:
            analysis_data: Raw analysis data from Gemini
            project_idea: Original project idea
            
        Returns:
            Validated AnalysisResult
        """
        return AnalysisResult(
            project_type=analysis_data.get('project_type', 'web_application'),
            features=analysis_data.get('features', []),
            target_audience=analysis_data.get('target_audience', ''),
            suggested_tech=analysis_data.get('suggested_tech', {}),
            confidence_score=float(analysis_data.get('confidence_score', 0.8)),
            needs_clarification=bool(analysis_data.get('needs_clarification', False)),
            clarifying_questions=analysis_data.get('clarifying_questions', [])
        )
    
    async def _fallback_analysis(self, project_idea: str) -> AnalysisResult:
        """Fallback analysis when structured generation fails.
        
        Args:
            project_idea: The project idea text
            
        Returns:
            Basic AnalysisResult
        """
        # Extract components individually
        project_type = await self.extract_project_type(project_idea)
        features = await self.identify_features(project_idea)
        suggested_tech = await self.suggest_technologies(project_idea, project_type)
        
        return AnalysisResult(
            project_type=project_type,
            features=features,
            target_audience="General users",
            suggested_tech=suggested_tech,
            confidence_score=0.7,
            needs_clarification=len(features) < 3,
            clarifying_questions=[]
        )
    
    def _get_default_tech_stack(self, project_type: str) -> Dict[str, Any]:
        """Get default technology stack based on project type.
        
        Args:
            project_type: The project type
            
        Returns:
            Default tech stack dictionary
        """
        defaults = {
            'web_application': {
                'language': 'Python',
                'framework': 'FastAPI',
                'database': 'PostgreSQL',
                'additional_tools': ['Redis', 'Docker'],
                'justification': 'FastAPI for high performance, PostgreSQL for reliability'
            },
            'mobile_application': {
                'language': 'Dart',
                'framework': 'Flutter',
                'database': 'Firebase',
                'additional_tools': ['Provider', 'Dio'],
                'justification': 'Flutter for cross-platform development'
            },
            'api_service': {
                'language': 'Python',
                'framework': 'FastAPI',
                'database': 'PostgreSQL',
                'additional_tools': ['Redis', 'Celery'],
                'justification': 'FastAPI for async performance, Redis for caching'
            },
            'desktop_application': {
                'language': 'Python',
                'framework': 'PyQt6',
                'database': 'SQLite',
                'additional_tools': ['Qt Designer'],
                'justification': 'PyQt6 for cross-platform desktop apps'
            }
        }
        
        return defaults.get(project_type, defaults['web_application'])
