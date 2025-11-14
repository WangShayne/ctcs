const Layout = () => import("@/layout/index.vue");

export default {
  path: "/user",
  name: "UserManagement",
  component: Layout,
  redirect: "/user/index",
  meta: {
    icon: "ep/user",
    title: "用户管理",
    rank: 11
  },
  children: [
    {
      path: "/user/index",
      name: "UserManagementPage",
      component: () => import("@/views/platform/user/index.vue"),
      meta: {
        title: "用户管理"
      }
    }
  ]
} satisfies RouteConfigsTable;
