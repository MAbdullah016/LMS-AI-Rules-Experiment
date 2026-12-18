/** Post sign-in route for learners (R-L01-03). */
export function learnerSignInDestination(firstLogin: boolean | undefined): string {
  return firstLogin === false ? '/my-courses' : '/orientation/overview';
}