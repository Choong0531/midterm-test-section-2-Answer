## Bug #1: 
Missing execute_tool Method in QueryRouter
## Error/Issue Observed: 
When running the demo, the error 'QueryRouter' object has no attribute 'execute_tool' occurred.
## LLM Assistance Used: 
I used the LLM to review the class definition and confirm that the execute_tool method was not defined inside QueryRouter.
## Root Cause: 
The execute_tool method existed in an earlier snippet but was never included in the final QueryRouter class implementation.
## Fix Applied: 
Added the execute_tool method into the QueryRouter class with proper integration to use the routing logic and execute the selected tool.




## Bug #2:
 Mismatched Prompt Variables in Parameter Extraction
## Error/Issue Observed:
 The param_chain.invoke call passed "tool_description" as a variable, but the PromptTemplate expected "available_tools".
## LLM Assistance Used: 
I used the LLM to cross-check the prompt template’s input_variables list with the arguments being passed at runtime.
## Root Cause:
 Variable naming inconsistency between the prompt definition (available_tools) and the invoke call (tool_description).
## Fix Applied: 
Changed the .invoke call to pass "available_tools" instead of "tool_description".


## Bug #3:
 General Chat Tool Returning “Understood.” Instead of Conversational Responses
## Error/Issue Observed:
 When a query was routed to general_chat, the response was a single word like “Understood.” instead of a natural reply.
## LLM Assistance Used:
 I used the LLM to review the fallback logic and prompts, identifying that the prompt for general chat did not instruct the model to converse.
## Root Cause:
 The general chat prompt was underspecified and caused the LLM to produce a minimal compliance answer.
## Fix Applied:
 Updated the general chat handler prompt to explicitly request a friendly, engaging conversational reply using the chat history.

## Bug #4: Calculator Adding Extra 1
## Error/Issue Observed:
Calculator returned 16 for "5 * 3" instead of 15, producing incorrect results for all mathematical operations.
## LLM Assistance Used:
Claude identified the unnecessary + 1 operation in the eval statement and provided a corrected implementation.
## Root Cause:
Code contained result = eval(expression) + 1 which added 1 to every calculation result.
## Fix Applied:
Removed the + 1 operation and improved error handling with specific exception types for division by zero, syntax errors, and name errors.

## Bug #5: Calculator Syntax Error with Commas
## Error/Issue Observed:
Calculator failed with "Invalid mathematical expression" error when receiving input like "5, , 3" instead of "53".
## LLM Assistance Used:
Claude diagnosed that the input format was incompatible with eval() and provided string cleaning logic.
## Root Cause:
Tool was receiving comma-separated arguments that needed to be converted to valid mathematical expression format.
## Fix Applied:
Added string preprocessing to remove commas and extra spaces, converting "5, , 3" to "53" before evaluation.

## Bug #6: News Tool Missing Import
## Error/Issue Observed:
News search tool would crash when called due to undefined random module.
## LLM Assistance Used:
Claude identified the missing import random statement needed for the random.sample() function.
## Root Cause:
Code used random.sample() without importing the random module at the top of the file.
## Fix Applied:
Added import random at the top of the file to make the random module available.

## Bug #7: General Chat Template Not Using Variables
## Error/Issue Observed:
Chat responses ignored conversation context and user message, returning philosophical analysis instead of natural conversation.
## LLM Assistance Used:
Claude fixed the prompt template to properly use the defined input variables for context and message.
## Root Cause:
Template contained static text "This is a correct prompt and it is correct" instead of {context} and {message} placeholders.
## Fix Applied:
Rewrote template to properly incorporate conversation context and user message using variable substitution.