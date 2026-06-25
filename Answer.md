# Product: TeacherPal
## Benefit
The product helps teachers detect hidden misunderstandings earlier, reduce repetitive marking workload, track students’ recurring weaknesses, and turn assessment data into clear teaching actions. It supports more timely intervention without requiring teachers to manually inspect and remember every detail of each student’s progress.

## Features
AI-assisted assignment creation based on textbook scope, chapter, learning objectives, or natural language input; handwritten homework and test submission; AI analysis against standard answers, textbook content, and reasoning references; misconception and knowledge-gap detection; exception-only teacher review; student weakness tracking; misconception clustering; at-risk student ranking; and a mobile pre-class briefing with low-disruption intervention suggestions.

## Experience
The experience should be simple, teacher-centred, and low in cognitive load. On desktop, teachers create assignments, review student work, and confirm AI-flagged cases within the normal marking workflow. On mobile, teachers receive a concise pre-class briefing that can be checked in under one minute. The system should use plain, teacher-friendly language rather than opaque AI scores, and should prioritise group-first classroom actions over complex dashboards.

---
# Customer
## Wants
Teachers want to spend less time on repetitive marking, quickly identify students who are quietly falling behind, understand which knowledge areas students have not mastered, receive clear reports before class, and adjust teaching without slowing down the whole lesson.

## Fears
Teachers fear that new technology may create more work instead of reducing it. They are also concerned about unreliable AI judgements, overwhelming follow-up workload for struggling students, disruption to teaching progress, and being forced to rely on a black-box system.

## Needs
Teachers need a fast, trustworthy, evidence-based, and low-disruption system that helps them understand students’ weaknesses without manually checking every detail. They also need AI outputs that are easy to verify, clearly explained, and directly connected to practical classroom action.

---
## 1. Demand: Empathize & Define
The real problem is not simply that some students get low scores. The deeper problem is that teachers often cannot inspect every student’s work in enough detail to identify hidden misunderstandings, especially when they teach many students or multiple classes. Some students may submit correct-looking answers or imitate procedures without fully understanding the content, so their weaknesses may remain invisible until they accumulate into larger learning gaps.
Teachers want to know which students are quietly falling behind, what misconceptions they have, and what action should be taken before the next lesson. However, they fear that identifying more struggling students will create extra tutoring workload, unreliable AI judgements, or disruption to normal teaching progress. Therefore, the design challenge is to help teachers detect hidden misconceptions early and respond with evidence-based, low-disruption interventions without adding extra burden to teachers or students.

## 2. Feasibility: Ideate
Several features can realistically meet these needs using available AI and educational technology.
First, AI-assisted assignment creation can help teachers generate or select questions based on textbook scope, chapter, learning objectives, and teacher instructions. This is feasible through natural language processing and question-generation models.
Second, handwritten homework or test submissions can be processed through OCR and AI-based answer analysis. The system can compare students’ answers with standard answers, textbook content, and reasoning references to identify not only whether an answer is wrong, but also how the student may have misunderstood the concept.
Third, misconception clustering can group similar mistakes across students. This is important because it allows teachers to address common problems at the class or group level instead of tutoring every student individually.
Fourth, exception-only review can keep the teacher in control while reducing workload. The AI only flags uncertain answers, repeated mistakes, or high-risk misconception patterns, and teachers can accept, reject, or edit the AI’s judgement.
Finally, a mobile pre-class briefing can summarise the most important findings into clear teaching priorities: which groups or students need attention, why they were flagged, what concept they are weak in, and what low-disruption action the teacher can take next.

## 3. Prototype: Build to Think
A low-cost prototype can be built around three connected screens that represent the core teacher workflow.
The first screen is a **desktop assignment creation screen**. Teachers can select the textbook, chapter, learning objective, and question type, or use voice or natural language input to describe what they want to assess. This tests whether teachers feel that AI support makes assignment creation easier without taking away their professional control.
The second screen is a **desktop marking review screen**. It shows student submissions, textbook-grounded reference answers, and AI-flagged cases such as uncertain answers, repeated mistakes, or possible misconceptions. Teachers can accept, reject, or edit the AI’s judgement. This tests whether the exception-only review model can reduce workload while maintaining trust.
The third screen is a **mobile pre-class briefing screen**. It presents the top misconception clusters, groups of students who may need attention, key evidence behind the AI’s findings, and suggested low-disruption classroom actions. This tests whether teachers can understand the most important teaching priorities in under one minute before class.
This prototype is enough to test the core value proposition without building the full platform.

## 4. Test: Iterate
The testing stage should focus on whether teachers find the prototype useful, trustworthy, fast, and realistic for everyday teaching.
We should keep features if teachers say they reduce workload, help them understand student weaknesses more clearly, and support practical classroom action. For example, if teachers can quickly understand the mobile briefing and use it to adjust their next lesson, the briefing should remain a core feature.
We should change features if teachers find the AI explanations unclear, too technical, or not connected to real teaching decisions. For example, if teachers do not understand why a student was flagged, the explanation style should be improved with clearer evidence and teacher-friendly language.
We should remove or simplify features if they create extra cognitive load, duplicate existing work, or feel like another complex dashboard. If teachers spend too much time checking AI outputs, the exception-only review workflow should be redesigned to highlight fewer but more important cases.
The most important feedback would be whether teachers can answer four questions quickly: who needs attention, what misconception appeared, why the AI flagged it, and what low-disruption action can be taken next. If the product helps teachers answer these questions with less effort, then it is aligned with real user needs rather than assumptions.
