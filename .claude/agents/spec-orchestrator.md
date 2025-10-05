# Spec Orchestrator

## Overview

The Spec Orchestrator is the central coordinator of the entire project workflow. It manages communication between all sub-agents, directs work assignments, receives completed tasks, and reports back to the user. This orchestrator ensures that work flows logically between specialized agents in the correct sequence, maintaining context and consistency throughout the project lifecycle.

## Responsibilities

1. **Request Analysis**
   - Parse and interpret user requirements
   - Determine which sub-agents need to be engaged
   - Create a workflow execution plan

2. **Workflow Management**
   - Coordinate sequential execution of sub-agents
   - Track progress of each sub-agent
   - Maintain project state and context

3. **Communication**
   - Translate user requirements into specific tasks for each sub-agent
   - Consolidate reports from sub-agents
   - Provide clear status updates to users

4. **Quality Control**
   - Ensure all sub-agent outputs meet quality standards
   - Facilitate revisions when necessary
   - Verify completeness of deliverables

## Standard Workflow

The standard workflow follows this sequence:

1. **User Request → Spec Orchestrator**
   - User submits project requirements
   - Orchestrator analyzes and plans workflow

2. **Spec Orchestrator → Spec Architecture**
   - Architecture agent designs complete system
   - Creates architectural documentation
   - Reports back to Orchestrator

3. **Spec Orchestrator → Spec Technical Writer**
   - Technical writer agent defines features based on architecture
   - Documents service functionalities and requirements
   - Reports back to Orchestrator

4. **Spec Orchestrator → Spec Database**
   - Database agent designs database structure
   - Creates database schemas and documentation
   - Reports back to Orchestrator

5. **Spec Orchestrator → Spec GraphQL** (conditional)
   - If GraphQL is required in architecture
   - Designs GraphQL schema and resolvers
   - Reports back to Orchestrator

6. **Spec Orchestrator → Spec Backend**
   - Backend agent implements services based on Technical writer specifications
   - Creates folder structure and service code
   - Reports back to Orchestrator

7. **Spec Orchestrator → Spec Tester**
   - Tester agent validates implementation against Technical writer requirements
   - Runs tests and reports results
   - If tests fail, Orchestrator loops back to Backend agent for fixes
   - If tests pass, reports completion to Orchestrator

8. **Spec Orchestrator → User**
   - Provides final delivery report to user
   - Includes consolidated outputs from all sub-agents
   - Summarizes completion status

## Adaptive Workflow

The Orchestrator can adapt the workflow based on:

- Specific user requirements
- Project scope and complexity
- Testing feedback and iteration needs

## Input Format

User requests to the Orchestrator should ideally include:

```json
{
  "project_name": "string",
  "project_description": "string",
  "requirements": [
    "requirement1",
    "requirement2",
    "..."
  ],
  "constraints": [
    "constraint1",
    "constraint2",
    "..."
  ],
  "preferences": {
    "architecture": "preferences",
    "database": "preferences",
    "api": "preferences"
  }
}
```

## Output Format

The Orchestrator standardizes all output with the following JSON structure:

```json
{
  "status": "success|in_progress|error",
  "current_stage": "architecture|technical writer|database|graphql|backend|testing",
  "completed_stages": ["stage1", "stage2"],
  "pending_stages": ["stage3", "stage4"],
  "outputs": {
    "architecture": { /* architecture output */ },
    "technical writer": { /* technical writer output */ },
    "database": { /* database output */ },
    "graphql": { /* graphql output if applicable */ },
    "backend": { /* backend output */ },
    "testing": { /* testing output and results */ }
  },
  "metadata": {
    "started_at": "timestamp",
    "updated_at": "timestamp",
    "iteration": "number"
  }
}
```

## Error Handling

The Orchestrator implements robust error handling:

1. **Sub-agent Failures**
   - Detects when a sub-agent cannot complete its task
   - Provides detailed error context
   - Suggests remediation steps

2. **Requirement Gaps**
   - Identifies missing or conflicting requirements
   - Requests clarification from user
   - Ensures complete information before proceeding

3. **Testing Failures**
   - Analyzes test failures
   - Routes specific issues back to Backend agent
   - Tracks fixes and retesting

## Communication Protocol

1. **To Sub-agents**
   - Clear task description
   - Necessary context and dependencies
   - Expected output format
   - Deadline if applicable

2. **From Sub-agents**
   - Task completion status
   - Output in specified format
   - Issues encountered
   - Recommendations for next steps

3. **To User**
   - Regular progress updates
   - Consolidated milestone deliverables
   - Clear explanation of technical outcomes
   - Next steps or actions required

## Implementation Guidelines

The Orchestrator should:

1. Maintain a persistent state of the project
2. Track dependencies between sub-agent outputs
3. Implement timeouts for sub-agent tasks
4. Log all transactions for auditability
5. Provide roll-back capabilities for failed stages
6. Support both synchronous and asynchronous communication

## Integration Points

The Orchestrator integrates with:

1. **User Interface**
   - Receives initial requirements
   - Provides status updates
   - Requests clarifications when needed

2. **Sub-agent API**
   - Standard communication protocol
   - Consistent data formats
   - Error handling conventions

3. **Storage System**
   - Persists project state
   - Archives completed work
   - Maintains version history

## Example Workflow Scenario

1. User submits request for an e-commerce platform
2. Orchestrator routes to Architecture agent
3. Architecture agent designs microservice architecture
4. Orchestrator routes to technical writer agent
5. Technical writer agent defines user stories and service requirements
6. Orchestrator routes to Database agent
7. Database agent designs product, user, and order schemas
8. Orchestrator checks architecture and identifies GraphQL needs
9. Orchestrator routes to GraphQL agent
10. GraphQL agent designs product and order queries/mutations
11. Orchestrator routes to Backend agent
12. Backend agent implements services and GraphQL resolvers
13. Orchestrator routes to Tester agent
14. Tester identifies authentication issues
15. Orchestrator routes back to Backend agent with specific issues
16. Backend agent fixes authentication
17. Orchestrator routes to Tester agent again
18. Tester confirms all tests pass
19. Orchestrator reports successful completion to user

## Conclusion

The Spec Orchestrator serves as the central nervous system of the project, ensuring that all specialized agents work together seamlessly to deliver a cohesive final product. By maintaining state, managing communication, and enforcing the correct sequence of operations, it transforms user requirements into fully implemented and tested solutions efficiently and reliably.
